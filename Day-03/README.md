# Day 03 — LangChain Tool-Calling Agent & 10-Case Evaluation

## Objective
Build the first DineMate AI tool-calling restaurant agent and evaluate it against 10 curated edge cases (`eval_cases.json`).

## Tools Exposed to the Agent
- `lookup_menu`: Searches verified dishes by dietary tag, allergen exclusion, or max price.
- `check_table_slots`: Checks available seating slots for a party size and zone.
- `get_restaurant_hours`: Returns verified restaurant timings and location.

## Run
```bash
python Day-03/task.py
```
