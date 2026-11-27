# DineMate AI — Development Roadmap

This roadmap tracks the end-to-end (A to Z) progression of **DineMate AI**, aligned across the 12-day implementation workspace (`Day-01` through `Day-12`).

## Phase 0 — Learning foundation (Days 1–3)

- [x] **Day 01:** Basic LLM restaurant concierge chatbot with LangChain and Groq (`Day-01/task.py`).
- [x] **Day 02:** Structured prompting, JSON extraction, manual memory, Python decorators, and exception handling (`Day-02/task.py`).
- [x] **Day-03:** First LangChain tool-calling restaurant agent and 10-case evaluation suite (`Day-03/task.py`, `Day-03/eval_cases.json`).
- [ ] Run Days 1–3 with a live `GROQ_API_KEY` and record live LLM evaluation scores alongside offline baseline checks.

## Phase 1 — Discovery and restaurant data schemas (Day 4)

- Interview 5–10 independent restaurant owners/hosts.
- Map table booking, menu/allergen query, and takeaway/catering workflows.
- Define strict Pydantic schemas for `MenuItem`, `TableSlot`, and `ReservationEnquiry`.
- Create validated sample datasets (`Day-04/sample_menu.csv`, `Day-04/sample_tables.csv`) with freshness timestamps.

Deliverable: validated restaurant workflow and typed data schemas (`Day-04/`).

## Phase 2 — Deterministic menu, allergen & table engine (Days 5 & 7)

- Load approved menu and table CSVs with freshness checks (`Day-05/`).
- Implement deterministic filtering by category, price ceiling, dietary tags (`veg`, `vegan`, `jain`, `gluten_free`), and allergen exclusions.
- Enforce fail-closed behaviour when menu data is stale or unavailable.
- Persist bookings, enquiry status, and audit logs in SQLite (`Day-07/`).

Deliverable: reliable menu/table lookup and persistent booking storage without autonomous messaging.

## Phase 3 — Reservation & enquiry qualification assistant (Day 6)

- Extract party size, date, time slot, seating preference, dietary notes, and occasion.
- Ask targeted clarifying questions when required fields are missing.
- Match requests against deterministic table capacity and menu filters.
- Generate staff-ready summaries and draft replies requiring host approval.

Deliverable: end-to-end enquiry qualification workflow (`Day-06/`).

## Phase 4 — Consent-aware messaging and follow-up (Day 8)

- Support one low-cost prototype channel (Telegram Bot API with dry-run mode).
- Enforce opt-in consent checks before drafting confirmation reminders or feedback requests.
- Implement rate limiting, retry decorators, and full outbound audit logging.

WhatsApp Business API integration is deferred until template approval, consent flows, and per-message costs are verified.

Deliverable: controlled follow-up and reminder workflow (`Day-08/`).

## Phase 5 — Restaurant policy & FAQ retrieval (Day 9)

- Index restaurant policies (hours, parking, corkage, dress code, private dining, allergen disclaimer).
- Use grounded retrieval returning exact section citations.
- Refuse unsupported claims cleanly and escalate edge cases to staff.

Deliverable: grounded restaurant knowledge assistant (`Day-09/`).

## Phase 6 — Staff operations dashboard and shift reporting (Day 10)

- Build a FastAPI backend and staff approval view.
- Display pending reservation approvals, menu availability status, and daily cover counts.
- Track API token usage and estimated operational cost per shift.

Deliverable: pilot-ready staff operations dashboard (`Day-10/`).

## Phase 7 — Multi-agent expansion & release-gate verification (Days 11–12)

- Separate Host, Menu/Allergen Advisor, Follow-up, and Shift Reporting roles with explicit contracts, timeouts, and handoff limits (`Day-11/`).
- Assemble the full A-to-Z DineMate AI pipeline and verify all release gates via automated tests (`Day-12/`).

Deliverable: modular multi-agent restaurant system + automated release-gate test suite.

## Release gates

Do not progress to a live restaurant customer pilot until:
- Menu prices, availability, and table counts are grounded in current approved records.
- Allergen queries never promise zero cross-contamination without human kitchen review.
- Staff approval is enforced for all external guest confirmations and booking changes.
- API keys and guest contact records are protected via `.gitignore` and environment variables.
- Automated tests pass for normal, missing, stale, conflicting, and allergen-sensitive inputs.
- A deterministic offline fallback operates cleanly if the LLM provider fails or times out.
