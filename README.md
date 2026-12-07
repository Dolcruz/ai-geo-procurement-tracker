# AI and geodata procurement on TED

A daily tracker of European public procurement notices that mention artificial intelligence or geodata, built on the official TED Search API (no account, no paid API). It runs every day at **06:49 Europe/Berlin** until 17 September 2027.

## Results so far

Snapshot of 6 December 2026, covering publication days from 3 September to 4 December 2026. Current numbers are always in the [`data` branch](https://github.com/Dolcruz/ai-geo-procurement-tracker/tree/data).

| | Notices |
| --- | --- |
| Unique notices matched | 699 |
| AI channel only | 392 |
| Geodata channel only | 297 |
| Both channels | 10 |

Complete weeks (12 so far, 7 to 13 September through 23 to 29 November) had between 41 and 67 matched notices each, with no clear trend yet. By notice stage: 420 competition notices, 228 result notices, 29 planning notices and 22 other or unknown.

Most frequent buyer countries: Germany (103), Spain (95) and France (60) in the AI channel; Germany (103), Romania (25) and the Netherlands (24) in the geodata channel.

**A match is not a confirmed AI or geodata procurement.** A first precision check on a random sample in November 2026 found that about 35% of AI matches (95% interval 22% to 51%) and about 60% of geodata matches (45% to 74%) were procurements actually about the topic. The rest matched because the term appears somewhere else in the notice, for example in the buyer's name or in standard text. Details, method and limits are in [docs/VALIDATION-2026-11.md](docs/VALIDATION-2026-11.md).

## Collection

Fixed full-text queries with English, German, French, Spanish and Italian terms form two channels: AI and geodata. The term list is in `config.json`. This is a documented slice, not a complete survey of European procurement.

Each publication day is queried separately until the end of the scroll result. A control query against the whole catalogue protects against false zero series when the search is not working. `checkQuerySyntax` stays **false** for data queries. Duplicates, timeouts, count mismatches and premature ends remain visible errors.

The first run covers 3 to 16 September 2026 as a historical backfill. After that, the last 14 completed days are checked again on every run. Earlier gaps are filled within the daily request budget. The current day is not treated as complete. A successful syntax check is not a successful data retrieval.

## Evaluation

`publication_daily.csv` and `publication_weekly.csv` show the series by publication date. Only seven completely queried days make a complete week. `notices.csv` contains buyers, countries, titles, CPV classes, notice types, procedure identifiers and links. Matches are unconfirmed topic candidates: generic AI wording can trigger a match as well. Samples have to be validated before drawing conclusions about the subject matter.

The identity of a record is the publication number. Several publications can belong to the same procedure. Planning, competition, result and change notices are kept apart. Where available, buyer and procedure identifier are combined. Advertised, awarded and spent amounts are different things. This version makes **no claim about contract values or spending totals**; that would need a separate, checked eForms evaluation per procedure and lot.

## How it runs

Everything runs on GitHub Actions. Code lives on `main`, the automatically committed observations on `data`. [Reports](https://github.com/Dolcruz/ai-geo-procurement-tracker/tree/data/reports) · [Runs](https://github.com/Dolcruz/ai-geo-procurement-tracker/actions/workflows/collect.yml).

The README on `data` shows the latest evaluation. `reports/` also contains `SUMMARY.md`, `latest.json`, `daily.csv`, `source_coverage.csv` and a self-contained HTML dashboard. Weekly comparisons without complete matching base data stay empty. For the development of demand, the publication series are what counts, not the number of matches in a moving retrieval window.

`observations/YYYY-MM-DD/*.json.gz` contains immutable observations including the original TED data fields. Repeated runs overwrite nothing. Configuration and measurement code together form the `protocol_id`; any change to them starts a separate series. `protocols/` archives the configuration. Actual retrieval time, publication date and first-seen date are kept apart.

Errors and partial results are stored first; an incomplete run then stays visibly red. No missing value is counted as zero. Schedules can start late on GitHub, and a software test alone does not prove complete source coverage.

### Why the generated reports are in German

The report text on the `data` branch is written by `tracker.py` and `common.py`. Both files are hashed into the `protocol_id`, so translating the strings in them would end the current series and start a new one. The code and its German report strings are therefore left as they are for now. This README, the validation report and the column names in all CSV files are in English.

## Operation and development

Run it immediately: **Actions → Daily observation → Run workflow**. Stop it by disabling the workflow; the data stays. Configuration is in `config.json`. Details in `SECURITY.md`.

Python 3.11+ standard library, no additional packages. Tests: `python -m unittest discover -v`, including a real Git store and restore cycle. GitHub Actions uses the allowance of the account; no services are purchased.

## License and attribution

Code: MIT, see [LICENSE](LICENSE).

Data: **TED / Publications Office of the European Union**, https://ted.europa.eu/, © European Union. TED data may be reused provided the source is credited and changes are indicated ([legal notice](https://ted.europa.eu/en/legal-notice)). The files on the `data` branch are a filtered and restructured extract of TED notice metadata.

## Primary sources

- https://docs.ted.europa.eu/api/latest/search.html
- https://docs.ted.europa.eu/ODS/latest/reuse/search-api.html
- https://ted.europa.eu/en/help/search-browse
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
