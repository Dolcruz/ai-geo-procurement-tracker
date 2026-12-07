# Security and operations

This repository is public. The `data` branch holds notice metadata from TED
(publication number and date, title, buyer name and country, CPV codes, notice
type, procedure identifier) and links to the notices. TED search is public and
no credentials are sent.

Requests use the fixed HTTPS API origin, no redirects, bounded budgets and server
Retry-After cooldowns. Result URLs are recorded, never executed or blindly followed.
Foreign notice text is untrusted. HTML is escaped and CSV formulas neutralized.
Data commits never force-push; existing snapshots remain immutable.

The collection workflow runs on schedule, on manual dispatch and on pushes to
`main`. It is not triggered by pull requests, so code from forks never runs
with write access to the `data` branch. The test workflow that runs on pull
requests has read-only permissions and no secrets.

GitHub Actions consumes the account's applicable minutes/storage allowance. This
project does not buy capacity, change billing limits or call model inference.
If runs are blocked, missing days remain gaps and are retried within the catch-up budget.
For high-volume multi-year studies use object storage for raw data. Maintain backups.
