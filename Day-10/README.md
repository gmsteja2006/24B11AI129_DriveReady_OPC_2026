# Day 10 — Staff Operations Dashboard & Shift Reporting (FastAPI)

## Objective
Expose a lightweight **FastAPI** staff operations service for hosts and managers to:
- View pending and confirmed reservation enquiries.
- Approve or decline pending bookings with staff attribution.
- Inspect daily shift cover summaries and LLM token/cost usage.

## Run
```bash
# Run offline API verification via FastAPI TestClient
python Day-10/task.py

# Or start local server on http://127.0.0.1:8000
python Day-10/task.py --serve
```
