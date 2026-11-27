# Day 12 — End-to-End Capstone Pipeline & Release Gate Tests

## Objective
Run the full A-to-Z **DineMate AI** restaurant workflow and validate all pilot **Release Gates** from `docs/DEVELOPMENT_ROADMAP.md` using `pytest`:
1. Grounded menu items, prices, and sold-out refusal.
2. Stale inventory fail-closed protection.
3. Allergen & dietary safety (`jain`, `nuts`, cross-contamination warning).
4. Large-group (`>10` guests) manager escalation.
5. Mandatory human host approval before booking confirmation.
6. Opt-in consent guard for outbound reminder/feedback messages.
7. Grounded RAG policy citations & refusal on unsupported topics.
8. FastAPI staff review endpoint integration.
9. Deterministic offline fallback when no LLM API key is configured.

## Run
```bash
python Day-12/task.py
pytest Day-12/test_release_gates.py -v
```
