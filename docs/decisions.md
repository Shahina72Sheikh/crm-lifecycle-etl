
# Project Decisions

## Assumptions

- Reference date is 2026-11-16.
- Email is used as the primary identifier for duplicate leads.
- The earliest lead record is retained for duplicate emails.
- Child records are mapped to the retained lead using email matching.
- Missing phone numbers do not automatically reject leads.
- Missing owners are allowed.
- Invalid emails and dates are quarantined.
- Lead scores are calculated using activity weights.
- SQL threshold is 60.
- Renewal window is 90 days.

## Technical Decisions

- Python and Pandas are used for ETL.
- SQLite is used as the warehouse.
- CSV files are used for team work queues.
- Pytest is used for automated testing.

## Trade-offs

- Email-based deduplication may combine records belonging to different people if they share an email.
- The pipeline currently performs full reloads.
- Historical lifecycle snapshots are not implemented.
- Business rules are currently maintained in Python code.

## Future Improvements

- Add incremental loading.
- Add configurable business rules.
- Maintain daily lifecycle snapshots.
- Improve duplicate record auditing.
- Add production monitoring and automated alerts.
