# Day 01 — Restaurant Concierge Chatbot (LangChain + Groq)

## Objective
Build the initial DineMate AI guest concierge chatbot using **LangChain** (`langchain-groq` / `ChatGroq`) with a grounded system prompt for **Spice & Ember Bistro**.

## Features
- Loads `GROQ_API_KEY` from `.env` via `python-dotenv`.
- Uses `ChatGroq` (defaults to `openai/gpt-oss-20b`, configurable via `GROQ_MODEL`) when `GROQ_API_KEY` is configured.
- Provides a safe offline deterministic fallback when no API key is set, so the script always runs cleanly.
- Enforces core DineMate AI guardrails: never invent prices, dishes, or table availability.

## Run
```bash
python Day-01/task.py
python Day-01/task.py --interactive
```
