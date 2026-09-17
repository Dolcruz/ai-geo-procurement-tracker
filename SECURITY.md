# Security and operations

Keep this repository private. TED search is public and no credentials are sent.
Requests use the fixed HTTPS API origin, no redirects, bounded budgets and server
Retry-After cooldowns. Result URLs are recorded, never executed or blindly followed.
Foreign notice text is untrusted. HTML is escaped and CSV formulas neutralized.
Data commits never force-push; existing snapshots remain immutable.

GitHub Actions consumes the account's applicable minutes/storage allowance. This
project does not buy capacity, change billing limits or call model inference.
If runs are blocked, missing days remain gaps and are retried within the catch-up budget.
For high-volume multi-year studies use object storage for raw data. Maintain backups.
