"""Reproducible precision sample for manual validation of query hits.

Usage:
  python scripts/validation_sample.py sample NOTICES_CSV OUT_CSV [--seed 20261105] [--n 40]
  python scripts/validation_sample.py summarize LABELLED_CSV

Standard library only. Reads data, never executes it.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
import random
from collections import Counter
from pathlib import Path

FIELDS = ['notice_id', 'channel', 'label', 'matched_term', 'evidence_snippet', 'title', 'url']
LABELS = ('relevant', 'incidental', 'boilerplate', 'incidental_or_boilerplate', 'unclear')


def notice_key(notice_id: str):
    number, year = notice_id.split('-')
    return int(year), int(number)


def title_text(raw: str) -> dict:
    try:
        value = json.loads(raw)
    except ValueError:
        return {'und': raw}
    return value if isinstance(value, dict) else {'und': str(value)}


def draw(rows: list[dict], topics: dict, seed: int, n: int) -> list[dict]:
    rng = random.Random(seed)
    out = []
    for channel in topics:  # config order: ai, then geo
        population = sorted((r for r in rows if channel in json.loads(r['retrieval_topics'])),
                            key=lambda r: notice_key(r['notice_id']))
        for r in rng.sample(population, min(n, len(population))):
            titles = title_text(r['title'])
            # Pre-fill only what is visible in the stored title; the full text is not part of notices.csv.
            terms = [t for t in topics[channel] if any(t.lower() in v.lower() for v in titles.values())]
            out.append({'notice_id': r['notice_id'], 'channel': channel, 'label': '',
                        'matched_term': '; '.join(terms), 'evidence_snippet': '',
                        'title': titles.get('eng') or next(iter(titles.values()), ''), 'url': r['url']})
    return out


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return math.nan, math.nan
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def summarize(rows: list[dict]) -> list[dict]:
    result = []
    for channel in sorted({r['channel'] for r in rows}):
        labels = Counter(r['label'] for r in rows if r['channel'] == channel)
        unknown = set(labels) - set(LABELS)
        if unknown:
            raise ValueError(f'Unknown labels: {sorted(unknown)}')
        n = sum(labels.values())
        for name, k in (('relevant', labels['relevant']),
                        ('relevant_or_incidental', labels['relevant'] + labels['incidental']),
                        ('relevant_if_unclear_counted', labels['relevant'] + labels['unclear'])):
            lo, hi = wilson(k, n)
            result.append({'channel': channel, 'measure': name, 'k': k, 'n': n,
                           'share': round(k / n, 3), 'wilson95_low': round(lo, 3), 'wilson95_high': round(hi, 3)})
        result.append({'channel': channel, 'measure': 'label_counts', 'k': dict(sorted(labels.items())), 'n': n})
    return result


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('sample')
    s.add_argument('notices'); s.add_argument('out')
    s.add_argument('--seed', type=int, default=20261105); s.add_argument('--n', type=int, default=40)
    s.add_argument('--config', default=str(Path(__file__).resolve().parent.parent / 'config.json'))
    m = sub.add_parser('summarize')
    m.add_argument('labelled')
    args = ap.parse_args()
    if args.cmd == 'sample':
        topics = json.loads(Path(args.config).read_text(encoding='utf-8'))['topics']
        with open(args.notices, encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        with open(args.out, 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, FIELDS)
            w.writeheader(); w.writerows(draw(rows, topics, args.seed, args.n))
    else:
        with open(args.labelled, encoding='utf-8', newline='') as f:
            for row in summarize(list(csv.DictReader(f))):
                print(json.dumps(row, ensure_ascii=False))


if __name__ == '__main__':
    main()
