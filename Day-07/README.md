# Day 07 — SQLite Reservation, Enquiry & Audit Logger

## Objective
Persist qualified restaurant enquiries, interaction audits, and staff approval decisions in a local SQLite database (`dinemate.db`), enforcing human-in-the-loop approval before a booking transitions to `confirmed`.

## Tables
- `enquiries`: Guest booking/enquiry details, status, and follow-up timestamp.
- `interaction_audits`: Every drafted reply, cited source IDs, and staff approval status.

## Run
```bash
python Day-07/task.py
```
