# Day 08 — Consent-Aware Follow-Up & Feedback Messaging

## Objective
Build a controlled outbound messaging service for reservation confirmation reminders and post-visit feedback drafts with:
- Strict opt-in consent enforcement (`consent_status == "granted"`).
- Mandatory staff approval before sending.
- Per-session rate limiting and retry handling.
- Optional Telegram Bot API delivery (`TELEGRAM_BOT_TOKEN`), defaulting to safe `dry_run=True`.

## Run
```bash
python Day-08/task.py
```
