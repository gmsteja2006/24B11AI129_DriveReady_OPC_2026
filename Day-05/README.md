# Day 05 — Deterministic Menu, Allergen & Table Availability Engine

## Objective
Implement deterministic Python filtering, freshness validation, table-capacity matching, and bill estimation using the validated Day-04 datasets—never relying on an LLM for math, pricing, or stock filtering.

## Capabilities
- Freshness check (`check_freshness`) that flags stale records when `last_verified_at` exceeds `max_age_hours`.
- Multi-criteria menu filter: category, dietary tags (`veg`, `vegan`, `jain`, `gluten_free`), allergen exclusion, max price, and availability.
- Best-fit table slot matcher with manager-escalation flag for parties over 10 guests.
- Exact INR subtotal + 5% GST bill estimator.

## Run
```bash
python Day-05/task.py
```
