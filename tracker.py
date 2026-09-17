"""TED publication flow, not active tenders, signed contracts or government spending."""
from __future__ import annotations
import json
import os
import re
import sys
from datetime import date,timedelta
from pathlib import Path
from collections import Counter
from common import Client, SourceError, digest, observation, histories, save_observation, report, write_csv, write_gzip

URL='https://api.ted.europa.eu/v3/notices/search'
LIMITATIONS=('Quelle: TED / Amt für Veröffentlichungen der Europäischen Union, https://ted.europa.eu/. '
'Gezählt werden eindeutige veröffentlichte Bekanntmachungen zu festen mehrsprachigen Volltextabfragen, nicht alle KI-/Geo-Aufträge, aktive Ausschreibungen oder tatsächlich ausgegebenes Geld. '
'Treffer sind zunächst unbestätigte Themenkandidaten; Boilerplate kann Treffer auslösen. '
'Berichtigungen, Planungen, Wettbewerbs- und Ergebnisbekanntmachungen bleiben getrennt. '
'Ein Verfahren kann mehrere Veröffentlichungen haben. Verfahrenskennungen werden nur mit Käuferangabe gruppiert; fehlende Kennungen werden nicht erfunden. '
'Publikationsdatum, Abrufdatum und erstmalige Beobachtung sind verschieden. '
'Die ersten 14 Tage werden rückwirkend abgefragt und als Backfill gekennzeichnet. '
'Der aktuelle Tag wird erst am Folgetag ausgewertet; 14 Tage Überlappung erfassen nachträgliche Indexänderungen. '
'Werte verschiedener Währungen sowie geschätzte und vergebene Summen werden NICHT ungeprüft addiert. Diese erste Version erhebt keine belastbaren Auftragswertsummen. '
'Unvollständig abgefragte Tage sind Datenlücken, keine Nullwerte.')


def strings(value):
    if isinstance(value,str):
        return [value]
    if isinstance(value,list):
        return [s for v in value for s in strings(v)]
    if isinstance(value,dict):
        return [s for v in value.values() for s in strings(v)]
    return []


def publication_day(value):
    text=strings(value)
    if len(text)!=1:
        raise SourceError('Missing/ambiguous TED publication date')
    s=text[0]
    if re.fullmatch(r'\d{8}',s):
        s=f'{s[:4]}-{s[4:6]}-{s[6:]}'
    try:
        return date.fromisoformat(s[:10]).isoformat()
    except ValueError:
        raise SourceError('Invalid TED publication date') from None


def normalize(row,topic,expected_day):
    ids=strings(row.get('publication-number'))
    if len(ids)!=1 or not re.fullmatch(r'\d{1,8}-\d{4}',ids[0]):
        raise SourceError('Invalid TED publication identity')
    day=publication_day(row.get('publication-date'))
    if day!=expected_day:
        raise SourceError('Notice outside requested publication day')
    types=strings(row.get('notice-type'))
    typ=types[0] if len(types)==1 else 'unknown'
    stage=('result' if typ.startswith('can-') else 'competition' if typ.startswith('cn-') else
           'planning' if typ.startswith('pin-') else 'change' if typ.startswith('corr') or typ=='change' else 'other_or_unknown')
    procedure=strings(row.get('procedure-identifier')); buyer=strings(row.get('buyer-name'))
    proc_key=digest([sorted(buyer),procedure[0]])[:24] if len(procedure)==1 and buyer else None
    return {'notice_id':ids[0],'publication_day':day,'title':row.get('notice-title'),
            'buyer':row.get('buyer-name'),'buyer_country':row.get('buyer-country'),
            'cpv':row.get('classification-cpv'),'notice_type':typ,'stage':stage,
            'procedure_identifier':row.get('procedure-identifier'),'buyer_scoped_procedure_key':proc_key,
            'retrieval_topics':[topic],'classification':'query_match_unreviewed',
            'url':f'https://ted.europa.eu/en/notice/-/detail/{ids[0]}','raw_sha256':digest(row),'raw':row}


def query_for(day,terms):
    if not terms or any(not isinstance(t,str) or any(c in t for c in ('"','\\','\n')) for t in terms):
        raise ValueError('Unsafe or empty search vocabulary')
    return 'publication-date = '+day.replace('-','')+' AND ('+' OR '.join('FT ~ "'+t+'"' for t in terms)+')'


def search_day(client,day,topic,terms,cfg):
    query=query_for(day,terms)
    body={'query':query,'fields':cfg['fields'],'limit':100,'scope':'ALL','checkQuerySyntax':False,'paginationMode':'ITERATION'}
    rows={};seen_tokens=set();count=None;pages=0
    errors=[]
    try:
        for _ in range(cfg['max_pages_per_query']):
            p=client.json(URL,body=body);pages+=1
            if not isinstance(p,dict) or not isinstance(p.get('notices'),list) or p.get('timedOut'):
                raise SourceError('TED response timed out or changed schema')
            total=p.get('totalNoticeCount')
            if isinstance(total,int) and not isinstance(total,bool):
                if count is not None and total!=count:
                    raise SourceError('TED result count changed inside scroll')
                count=total
            incoming=p['notices']
            for raw in incoming:
                r=normalize(raw,topic,day)
                if r['notice_id'] in rows:
                    raise SourceError('Duplicate notice inside TED scroll; consistency not established')
                rows[r['notice_id']]=r
            if not incoming:
                if count is not None and len(rows)!=count:
                    raise SourceError('TED total does not match retrieved unique notices')
                return list(rows.values()),{'source':topic,'publication_day':day,'status':'complete','count':len(rows),'pages':pages,'advertised_total':count,'query':query}
            token=p.get('iterationNextToken')
            if not token:
                if count is not None and len(rows)!=count:
                    raise SourceError('TED premature end; count mismatch')
                return list(rows.values()),{'source':topic,'publication_day':day,'status':'complete','count':len(rows),'pages':pages,'advertised_total':count,'query':query}
            if not isinstance(token,str) or token in seen_tokens:
                raise SourceError('Repeated or malformed TED iteration token')
            seen_tokens.add(token)
            body={**body,'iterationNextToken':token}
        raise SourceError('TED page limit reached; partial observation retained')
    except SourceError as e:
        return list(rows.values()),{'source':topic,'publication_day':day,'status':'partial' if rows else 'error','count':len(rows),'pages':pages,'query':query,'error':str(e)}


def target_days(today,cfg,history,protocol):
    end=date.fromisoformat(today)-timedelta(days=1)
    beginning=date.fromisoformat(cfg['publication_start'])
    days=[]
    d=beginning
    while d<=end:
        days.append(d.isoformat());d+=timedelta(days=1)
    covered={(s['publication_day'],s['source']) for o in history if o['protocol_id']==protocol for s in o['sources'] if s.get('status')=='complete' and 'publication_day' in s}
    topics=list(cfg['topics'])
    missing=[d for d in days if any((d,t) not in covered for t in topics)]
    recent=days[-cfg['replay_days']:]
    # Prioritize recent completeness, then automatically repair old gaps within the budget.
    selected=list(dict.fromkeys(recent+missing))[:cfg['max_days_per_run']]
    return sorted(selected)


def merge_records(records):
    merged={}
    for r in records:
        if r['notice_id'] not in merged:
            merged[r['notice_id']]=dict(r)
        else:
            prev=merged[r['notice_id']]
            prev['retrieval_topics']=sorted(set(prev['retrieval_topics']+r['retrieval_topics']))
    return sorted(merged.values(),key=lambda r:(r['publication_day'],r['notice_id']))


def publication_series(history,protocol,topics):
    selected={}
    for o in sorted(history,key=lambda x:x['observed_at']):
        if o['protocol_id']!=protocol:
            continue
        for s in o['sources']:
            if 'publication_day' not in s:
                continue
            key=(s['publication_day'],s['source'])
            if s['status']=='complete' or key not in selected or selected[key][0]['status']!='complete':
                ids={r['notice_id'] for r in o['records'] if r['publication_day']==s['publication_day'] and s['source'] in r['retrieval_topics']}
                selected[key]=(s,ids,o['observed_at'])
    result=[]
    for d in sorted({k[0] for k in selected}):
        items=[selected.get((d,t)) for t in topics]
        complete=all(item and item[0]['status']=='complete' for item in items)
        ids=set().union(*(item[1] for item in items if item))
        row={'publication_day':d,'protocol_id':protocol,'status':'complete' if complete else 'partial',
             'unique_notices':len(ids) if complete else None,'observed_notices_lower_bound':len(ids),
             'last_checked_at':max(item[2] for item in items if item)}
        for t in topics:
            item=selected.get((d,t))
            row[t+'_notices']=len(item[1]) if item and item[0]['status']=='complete' else None
        result.append(row)
    return result


def collect(root,cfg,client=None):
    client=client or Client({'api.ted.europa.eu'},interval=1.5,max_requests=200)
    obs=observation(cfg)
    history=histories(root)
    days=target_days(obs['day'],cfg,history,obs['protocol_id'])
    obs['publication_days_requested']=days
    all_records=[]
    # checkQuerySyntax=True validates only and returns no search results. Keep it False.
    if cfg.get('healthcheck',False):
        try:
            health=client.json(URL,body={'query':'OJ = () SORT BY PD DESC','fields':['publication-number','publication-date'],
                                         'limit':1,'page':1,'scope':'ALL','checkQuerySyntax':False,'paginationMode':'PAGE_NUMBER'})
            if not health.get('notices') or health.get('timedOut'):
                raise SourceError('TED whole-catalog health query returned no notices; refusing fabricated zero counts')
            latest_publication=publication_day(health['notices'][0].get('publication-date'))
            obs['source_latest_publication_day']=latest_publication
            if (date.fromisoformat(obs['day'])-date.fromisoformat(latest_publication)).days>7:
                raise SourceError('TED catalog appears over seven days stale')
            obs['sources'].append({'source':'ted_healthcheck','status':'complete','count':1,'latest_publication_day':latest_publication})
        except SourceError as exc:
            obs['status']='partial'
            obs['sources'].append({'source':'ted_healthcheck','status':'error','error':str(exc)})
            days=[]
    for day in days:
        for topic,terms in cfg['topics'].items():
            rows,coverage=search_day(client,day,topic,terms,cfg)
            all_records+=rows;obs['sources'].append(coverage)
            if coverage['status']!='complete':
                obs['status']='partial'
            print(json.dumps({k:v for k,v in coverage.items() if k!='query'},ensure_ascii=True),flush=True)
    obs['records']=merge_records(all_records)
    obs['metrics']={'publication_days_requested':len(days),'complete_topic_day_queries':sum(s['status']=='complete' for s in obs['sources'] if 'publication_day' in s),
                    'topic_day_queries':sum('publication_day' in s for s in obs['sources']),'unique_notices_observed_in_window':len(obs['records']),
                    'ai_query_candidates_observed':sum('ai' in r['retrieval_topics'] for r in obs['records']),
                    'geo_query_candidates_observed':sum('geo' in r['retrieval_topics'] for r in obs['records'])}
    obs['historical_backfill']=not any(o['protocol_id']==obs['protocol_id'] for o in history)
    save_observation(root,obs,cfg)
    history=histories(root)
    pub=publication_series(history,obs['protocol_id'],cfg['topics'])
    write_csv(root/'reports'/'publication_daily.csv',pub)
    weekly=[]
    for monday in sorted({date.fromisoformat(r['publication_day'])-timedelta(days=date.fromisoformat(r['publication_day']).weekday()) for r in pub}):
        calendar=[(monday+timedelta(days=d)).isoformat() for d in range(7)]
        part=[r for r in pub if r['publication_day'] in calendar]
        complete=len(part)==7 and all(r['status']=='complete' for r in part)
        weekly.append({'week_start':monday.isoformat(),'protocol_id':obs['protocol_id'],'status':'complete' if complete else 'incomplete',
                       'days_covered':sum(r['status']=='complete' for r in part),'unique_publications':sum(r['unique_notices'] for r in part) if complete else None})
    write_csv(root/'reports'/'publication_weekly.csv',weekly)
    catalog={}
    first_seen={}
    for o in sorted(history,key=lambda o:o['observed_at']):
        if o['protocol_id']!=obs['protocol_id']:
            continue
        for r in o['records']:
            first_seen.setdefault(r['notice_id'],o['observed_at'])
            catalog[r['notice_id']]={k:v for k,v in r.items() if k!='raw'}
            catalog[r['notice_id']]['first_observed_at']=first_seen[r['notice_id']]
            catalog[r['notice_id']]['last_observed_at']=o['observed_at']
    write_csv(root/'reports'/'notices.csv',list(catalog.values()))
    stages=Counter(r['stage'] for r in catalog.values())
    write_csv(root/'reports'/'stages.csv',[{'stage':k,'unique_observed_notices':v} for k,v in stages.items()])
    report(root,obs,'KI- und Geodaten-Bekanntmachungen auf TED',LIMITATIONS)
    return 0 if obs['status']=='complete' else 2

if __name__=='__main__':
    sys.exit(collect(Path(os.getenv('DATA_DIR','.data')),json.loads(Path('config.json').read_text())))
