import unittest,json,tempfile
from pathlib import Path
import tracker
from common import SourceError

DAY='2026-09-16'
CFG={'fields':['publication-number'],'max_pages_per_query':3}

def raw(n='1-2026'):
    return {'publication-number':n,'publication-date':DAY,'notice-title':{'eng':['AI maps']},'buyer-name':{'eng':['Town']},'procedure-identifier':['abc'],'notice-type':['can-standard']}

class Fake:
    def __init__(self,*pages):self.pages=iter(pages)
    def json(self,*a,**kw):
        p=next(self.pages)
        if isinstance(p,Exception):raise p
        return p

class TEDTests(unittest.TestCase):
    def test_nested_text(self):self.assertEqual(tracker.strings({'eng':['title']}),['title'])
    def test_date_formats(self):
        self.assertEqual(tracker.publication_day(['20260916']),DAY)
        self.assertEqual(tracker.publication_day('2026-09-16+02:00'),DAY)
    def test_id_missing_rejected(self):
        with self.assertRaises(SourceError):tracker.normalize({},'ai',DAY)
    def test_notice_day_mismatch(self):
        with self.assertRaises(SourceError):tracker.normalize(raw(),'ai','2026-09-15')
    def test_notice_type_not_spending(self):self.assertEqual(tracker.normalize(raw(),'ai',DAY)['stage'],'result')
    def test_query_terms_validated(self):
        with self.assertRaises(ValueError):tracker.query_for(DAY,['x" OR OJ=()'])
    def test_scroll_until_empty(self):
        rows,s=tracker.search_day(Fake({'notices':[raw()],'iterationNextToken':'a','totalNoticeCount':1},{'notices':[],'totalNoticeCount':1}),DAY,'ai',['AI'],CFG)
        self.assertEqual(s['status'],'complete');self.assertEqual(len(rows),1)
    def test_duplicate_scroll_partial(self):
        rows,s=tracker.search_day(Fake({'notices':[raw()],'iterationNextToken':'a'},{'notices':[raw()],'iterationNextToken':'b'}),DAY,'ai',['AI'],CFG)
        self.assertEqual(s['status'],'partial')
    def test_no_count_empty_is_zero(self):
        rows,s=tracker.search_day(Fake({'notices':[],'totalNoticeCount':None}),DAY,'ai',['AI'],CFG)
        self.assertEqual(s['status'],'complete');self.assertEqual(s['count'],0)
    def test_http_error_not_zero(self):
        rows,s=tracker.search_day(Fake(SourceError('429')),DAY,'ai',['AI'],CFG)
        self.assertEqual(s['status'],'error')
    def test_count_mismatch_partial(self):
        rows,s=tracker.search_day(Fake({'notices':[raw()],'totalNoticeCount':2}),DAY,'ai',['AI'],CFG)
        self.assertEqual(s['status'],'partial')
    def test_timeout_not_complete(self):
        _,s=tracker.search_day(Fake({'notices':[],'timedOut':True}),DAY,'ai',['AI'],CFG)
        self.assertEqual(s['status'],'error')
    def test_cross_topic_dedup(self):
        a,b=tracker.normalize(raw(),'ai',DAY),tracker.normalize(raw(),'geo',DAY)
        r=tracker.merge_records([a,b]);self.assertEqual(len(r),1);self.assertEqual(r[0]['retrieval_topics'],['ai','geo'])
    def test_current_day_not_requested(self):
        cfg={'publication_start':'2026-09-03','replay_days':14,'max_days_per_run':21,'topics':{'ai':[],'geo':[]}}
        ds=tracker.target_days('2026-09-17',cfg,[],'p')
        self.assertEqual(ds[-1],DAY);self.assertEqual(len(ds),14)
    def test_publication_series_not_partial_zero(self):
        h=[{'protocol_id':'p','observed_at':'a','records':[],'sources':[{'source':'ai','publication_day':DAY,'status':'error'}]}]
        self.assertIsNone(tracker.publication_series(h,'p',['ai','geo'])[0]['unique_notices'])
    def test_weekly_backfill_no_fake_first_observed(self):
        cfg={'publication_start':DAY,'replay_days':14,'max_days_per_run':21,'topics':{'ai':['AI'],'geo':['maps']},**CFG}
        # Mock local day so this is a single completed calendar day.
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d,patch('common.now',return_value='2026-09-17T10:00:00+00:00'):
            code=tracker.collect(Path(d),cfg,Fake({'notices':[raw()]},{'notices':[]}))
            self.assertEqual(code,0)
            self.assertIn('2026-09-17', (Path(d)/'reports/notices.csv').read_text())
