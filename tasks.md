# DineMate AI — Day-by-Day Tasks (Days 01–12)

This file explains what each day builds, how it works, and what it does. The project is an
AI co-pilot for a restaurant called **Spice & Ember Bistro** (Modern Indian & Wood-Fired Bistro,
Indiranagar 100ft Road, Bengaluru). Each day adds one layer of the A-to-Z system.

> Note: Days 01–05 contain full working code. Days 06–12 folders are currently empty (their content
> was removed in a refactor commit); for those days this file documents the intended design from the
> project roadmap and architecture docs.

---

## Day 01 — Basic LLM Restaurant Concierge Chatbot

**What it does:** A chatbot named **DineMate AI** that answers guest questions about opening hours,
allergies, and table enquiries.

**How it works:**
- Uses **LangChain** (`ChatGroq`) with a grounded system prompt that restricts the bot to known facts:
  - Hours: Tue–Sun, 12:00 PM–11:00 PM (closed Mondays).
  - Cuisine: Modern Indian & Wood-Fired Bistro.
  - Location: Indiranagar 100ft Road, Bengaluru.
- Reads `GROQ_API_KEY` from `.env` via `python-dotenv`.
- If no API key is present, it runs an **offline deterministic fallback** that keyword-matches the
  guest message (hours / allergy / booking) and returns a safe canned reply.
- Guardrails: never invent prices, dishes, or confirm bookings; severe allergies and 8+ guests are
  escalated to staff.
- Has a demo mode (sample questions) and an `--interactive` chat loop.

---

## Day 02 — Structured Prompting, JSON Extraction, Memory, Decorators & Errors

**What it does:** Turns free-text guest messages into a structured booking/enquiry JSON object, while
keeping conversation context across turns.

**How it works:**
- **Structured prompting:** a system prompt asks the LLM to output strict JSON (intent, guest name,
  party size, date, time, zone, dietary tags, allergens, missing fields).
- **Safe parsing:** `_parse_json_safely()` strips markdown fences and raises
  `LLMResponseParseError` on invalid JSON.
- **Offline fallback parser:** `_deterministic_extract()` uses regex/keywords to fill the same JSON
  fields when no API key is available.
- **ManualMemory:** a dataclass with a bounded sliding window (`max_turns`, default 6) that stores
  user/assistant turns and converts them to LangChain messages.
- **Decorators:** `@timed` logs function latency, `@retry_on_error` retries transient failures.
- **Custom errors:** `InvalidEnquiryError` (bad input) and `LLMResponseParseError` (bad output).
- Demo runs two turns and then shows clean handling of an empty-message validation error.

---

## Day 03 — First Tool-Calling Agent + 10-Case Evaluation

**What it does:** An agent that calls real restaurant tools instead of guessing, then scores itself
against 10 curated test cases.

**How it works:**
- Three tools exposed with LangChain's `@tool`:
  - `lookup_menu` — search dishes by keyword, dietary tag, or max price.
  - `check_table_slots` — find available tables by party size, zone, and time; flags parties >10 for
    manager approval.
  - `get_restaurant_hours` — returns verified hours, location, and parking info.
- With a key, the tools are bound to the Groq LLM and the agent loops (up to 3 rounds) executing tool
  calls and feeding results back.
- Without a key, `_offline_agent()` is a deterministic keyword router that enforces the same policy
  (e.g. refuses "free VIP" prompt injection, handles Jain/gluten/allergy/large-party queries).
- `run_evaluation()` loads `eval_cases.json`, checks required keywords and expected tools, and prints
  PASS/FAIL for each case plus an overall score.

---

## Day 04 — Typed Pydantic Schemas & CSV Dataset Validation

**What it does:** Defines the restaurant's core data models and validates real sample datasets.

**How it works:**
- Pydantic models:
  - `MenuItem` — id, name, category, price (>0), dietary tags, allergens, spice level, availability,
    last verified timestamp, source record id.
  - `TableSlot` — table id, zone, capacity (1–20), slot time, status, last verified timestamp.
  - `ReservationEnquiry` — enquiry id, guest, channel, consent, party size (1–50), date/time, zone,
    dietary notes, occasion, status.
  - `InteractionAudit` — interaction id, enquiry id, channel, summary, cited sources, staff approval
    status, created timestamp.
- Validators convert pipe-delimited strings like `veg|jain` into lists (`"none"` → empty list).
- `load_menu_csv()` and `load_tables_csv()` parse `sample_menu.csv` and `sample_tables.csv` into the
  typed models, then print counts and a sample reservation as JSON.

---

## Day 05 — Deterministic Menu, Allergen, Freshness, Table & Pricing Engine

**What it does:** Does all filtering, freshness checking, table matching, and billing with plain Python
— never with the LLM — so numbers and safety rules are exact.

**How it works:**
- Reuses Day 04 schemas and CSV data via dynamic module loading.
- `check_freshness()` — returns True if a record was verified within `max_age_hours` (default 24).
- `filter_menu()` — filters by category, required dietary tags (all must match), allergen exclusions,
  max price, and availability; raises `StaleDataError` when `fail_on_stale=True` and data is old;
  results sorted by price.
- `find_matching_tables()` — returns available tables whose capacity fits the party, optionally
  filtered by zone/time; parties >10 trigger `escalation_required` (manager approval).
- `calculate_order_estimate()` — sums prices, adds 5% GST, and returns subtotal/GST/total in INR;
  rejects unknown or unavailable items.
- Demo prints Jain nut-free dishes, matching patio tables for 4 at 20:00, and a sample bill.

---

## Day 06 — Reservation & Enquiry Qualification Assistant (staff-approved drafts)

**Status:** Content removed from the repo; intended design below.

**What it does:** Guides a guest through a complete reservation request and produces a staff-ready
summary/draft reply that a host must approve before anything is sent.

**How it would work:**
- Extract party size, date, time slot, seating preference, dietary notes, and occasion.
- Ask targeted clarifying questions for any missing required fields.
- Match the request against Day 05 deterministic table-capacity and menu filters.
- Generate a clean summary and draft confirmation that stays in a pending-approval queue — no
  autonomous confirmations.

---

## Day 07 — SQLite Reservation, Order-Enquiry & Audit Logger

**Status:** Content removed from the repo; intended design below.

**What it does:** Persists bookings, enquiry status, and an audit trail so nothing lives only in
memory or chat.

**How it would work:**
- SQLite tables for reservations, order enquiries, and interaction audit logs.
- Writes records after staff approval, tracks status changes, and stores what sources/tools were used.
- Provides the data layer used by later days (dashboard, follow-ups, release tests).

---

## Day 08 — Consent-Aware Follow-Up, Reminder & Feedback Messaging (Telegram-ready)

**Status:** Content removed from the repo; intended design below.

**What it does:** Sends (or drafts) reminders, follow-ups, and feedback requests only to guests who
opted in.

**How it would work:**
- Telegram Bot API prototype with a dry-run mode (no real messages unless enabled).
- Enforces consent checks before every outbound message; respects declined/pending consent.
- Adds rate limiting, retry decorators, and full outbound audit logging.
- WhatsApp integration is deferred until templates, consent flow, and per-message costs are verified.

---

## Day 09 — Grounded Policy, Allergen Matrix & FAQ Knowledge Retrieval (RAG)

**Status:** Content removed from the repo; intended design below.

**What it does:** Answers policy and FAQ questions (hours, parking, corkage, dress code, private
dining, allergen disclaimers) using retrieval over approved documents.

**How it would work:**
- Index the restaurant's Markdown/policy documents into a searchable knowledge base.
- Retrieval-Augmented Generation returns answers with exact section citations.
- Refuses unsupported claims cleanly and escalates edge cases to staff.

---

## Day 10 — Staff Operations Dashboard (FastAPI) & Daily Shift Summary

**Status:** Content removed from the repo; intended design below.

**What it does:** Gives restaurant staff a web dashboard to review pending approvals and understand
the shift at a glance.

**How it would work:**
- FastAPI backend with authenticated staff views.
- Shows pending reservation approvals, menu availability status, and daily cover counts.
- Tracks API token usage and estimated operational cost per shift, plus a daily summary.

---

## Day 11 — Modular Multi-Agent Restaurant Orchestrator with Typed Contracts

**Status:** Content removed from the repo; intended design below.

**What it does:** Splits responsibilities into focused agents that talk through strict typed contracts.

**How it would work:**
- Separate roles: **Host/Reservation**, **Menu & Allergen Advisor**, **Follow-up**, and
  **Shift Reporting** agents.
- Each agent has explicit input/output schemas, timeouts, and handoff limits.
- An orchestrator routes work to the right agent while deterministic services still handle math,
  filtering, and pricing.

---

## Day 12 — End-to-End Capstone Pipeline & Automated Release-Gate Tests

**Status:** Content removed from the repo; intended design below.

**What it does:** Wires all previous days into one complete pipeline and proves it is safe to release
through automated tests.

**How it would work:**
- Assemble the full guest flow: intake → extraction → validation → menu/table checks → draft → staff
  approval → persistence → follow-up → reporting.
- `pytest Day-12/test_release_gates.py -v` verifies normal, missing, stale, conflicting, and
  allergen-sensitive inputs.
- Release gates include: grounded prices/availability/tables, no zero-contamination promises without
  kitchen review, staff approval for all external confirmations, secret protection via `.gitignore`
  and env vars, and a working deterministic offline fallback.

---

## How the Whole System Fits Together

1. **Guest sends a message** → Day 01 concierge / Day 03 agent.
2. **Message is understood** → Day 02 structured JSON extraction with memory.
3. **Data is trusted and validated** → Day 04 typed schemas + CSV freshness.
4. **Decisions are computed deterministically** → Day 05 menu/allergen/table/pricing engine.
5. **Reservation is qualified and drafted** → Day 06 (staff-approved).
6. **Everything is saved and audited** → Day 07 SQLite.
7. **Follow-ups respect consent** → Day 08 messaging.
8. **Policy answers are grounded** → Day 09 RAG.
9. **Staff review and operate** → Day 10 dashboard.
10. **Agents divide the work** → Day 11 orchestrator.
11. **The pipeline is tested end to end** → Day 12 release gates.

**Core principle:** the LLM handles language and intent, while plain Python handles math, filtering,
freshness, pricing, and safety. Nothing is confirmed or sent without human staff approval.
