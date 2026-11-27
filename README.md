# DriveReady OPC 2026 — DineMate AI (Restaurant AI Co-Pilot)

Project structure for AI/ML and LLM agent development, tailored end-to-end (A to Z) for **DineMate AI**, an AI guest experience, reservation, menu advisory, and operations co-pilot for independent restaurants.

## Repository Structure

```text
24B11AI129_DriveReady_OPC_2026-main/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── docs/
│   ├── PRODUCT_VISION.md
│   ├── BUSINESS_MODEL.md
│   ├── SYSTEM_ARCHITECTURE.md
│   └── DEVELOPMENT_ROADMAP.md
├── Day-01/   # Basic LLM guest concierge chatbot (LangChain + Groq)
├── Day-02/   # Structured JSON extraction, manual memory, decorators, error handling
├── Day-03/   # First LangChain tool-calling agent + 10-case evaluation suite
├── Day-04/   # Restaurant discovery schemas & validated menu/table datasets
├── Day-05/   # Deterministic menu, allergen, budget & table availability engine
├── Day-06/   # Reservation & enquiry qualification assistant with staff-approved drafts
├── Day-07/   # SQLite reservation, order-enquiry & audit logger
├── Day-08/   # Consent-aware follow-up, reminder & feedback messaging (Telegram-ready)
├── Day-09/   # Grounded policy, allergen matrix & FAQ knowledge retrieval (RAG)
├── Day-10/   # Staff operations dashboard (FastAPI) & daily shift summary
├── Day-11/   # Modular multi-agent restaurant orchestrator with typed contracts
└── Day-12/   # End-to-end capstone pipeline & automated release-gate tests
```

## Quick Setup

1. Install dependencies (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```
2. Configure API keys:
   - Copy `.env.example` to `.env` and add `GROQ_API_KEY` (get one from [console.groq.com](https://console.groq.com)).
   - Every `Day-XX/task.py` also includes a safe **offline deterministic fallback mode** so you can run, test, and evaluate workflows even before adding live API keys.
3. Run any day's module:
   ```bash
   python Day-01/task.py
   ```
4. Run the Day-12 release-gate test suite:
   ```bash
   pytest Day-12/test_release_gates.py -v
   ```
