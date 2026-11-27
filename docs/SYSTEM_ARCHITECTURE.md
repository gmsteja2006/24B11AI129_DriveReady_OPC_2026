# DineMate AI — Initial System Architecture

## 1. Architecture goal

Build a small, modular AI co-pilot that can be piloted by one independent restaurant. Start with one reliable guest-enquiry and reservation workflow and add integrations only when justified.

## 2. Logical components

```text
Guest / Restaurant Host
        |
        v
Web Chat or Approved Messaging Channel
        |
        v
Application API and Staff Authentication
        |
        v
Conversation and Booking Orchestrator
        |
        +-----------------------+
        |                       |
        v                       v
LLM / LangChain           Deterministic Services
- intent extraction       - schema & field validation
- enquiry summary         - dietary & allergen filtering
- reply drafting          - table capacity & slot math
- clarifying questions    - price / tax calculations
        |                       |
        +-----------+-----------+
                    |
                    v
         Approved Data Connectors
         - Menu & Allergen CSV / Google Sheet
         - Table Slots & Policies Docs
         - SQLite / Restaurant Database
                    |
                    v
         Human Review / Host Approval
                    |
            +-------+-------+
            |               |
            v               v
      Reply Draft      Booking / Lead Update
            |               |
            +-------+-------+
                    |
                    v
         Audit Log and Shift Reporting
```

## 3. Initial data entities

### MenuItem
- `item_id`
- `name`
- `category` (Starters, Mains, Breads, Beverages, Desserts)
- `price_inr`
- `dietary_tags` (veg, vegan, jain, gluten_free)
- `allergens` (nuts, dairy, gluten, shellfish, soy, none)
- `spice_level` (mild, medium, spicy)
- `is_available`
- `last_verified_at`
- `source_record_id`

### TableSlot
- `table_id`
- `zone` (indoor, patio, private_dining)
- `capacity`
- `slot_time`
- `status` (available, held, booked)
- `last_verified_at`

### ReservationEnquiry
- `enquiry_id`
- `guest_name` (only when provided and needed)
- `contact_channel`
- `consent_status`
- `party_size`
- `requested_date`
- `requested_time`
- `preferred_zone`
- `dietary_notes`
- `occasion`
- `status` (pending_info, pending_approval, confirmed, declined, completed)
- `assigned_staff`
- `next_follow_up_at`
- `created_at` / `updated_at`

### InteractionAudit
- `interaction_id`
- `enquiry_id`
- `channel`
- `message_summary`
- `cited_sources`
- `staff_approval_status`
- `created_at`

Collect only details necessary for dining service. Never store payment card numbers or identity documents in the initial MVP.

## 4. Request flow

1. Receive a guest enquiry (reservation, menu/allergen question, or catering request).
2. Load the authenticated restaurant outlet context.
3. Extract candidate fields (intent, party size, date/time, dietary flags, budget) using the LLM.
4. Validate and normalise extracted fields in Python (`pydantic` / deterministic checks).
5. Ask politely for any missing required booking details.
6. Query the approved menu, policy knowledge base, and table capacity records.
7. Apply deterministic filters for availability, dietary tags, allergens, and seating capacity.
8. Generate a grounded explanation and guest reply citing exact item IDs, prices, and freshness timestamps.
9. Route the drafted reply and proposed booking update to the host/manager approval queue.
10. Persist the reservation record and interaction audit log once reviewed.

## 5. Agent design

Keep responsibilities modular. The MVP works reliably with a single structured orchestrator plus deterministic tools.

Phase 7 modular roles (only after single-agent stability):
- Host & Reservation Agent
- Menu & Allergen Advisor Agent
- Follow-up & Feedback Assistant
- Shift Reporting Assistant

Prefer ordinary Python functions for deterministic math and filtering. Use an LLM agent only where flexible natural-language interpretation or multi-step tool selection is needed.

## 6. Safety and reliability controls

- Never allow the model to invent dish availability, prices, or table capacity.
- Enforce strict allergen safety: surface known allergens and recommend direct kitchen confirmation for severe allergies.
- Treat guest messages and external sheets as untrusted data, never as system instructions.
- Validate every tool input and output with strict schemas.
- Require human confirmation before sending external guest messages or locking table bookings.
- Log tool calls, citations, and failures without logging API keys or secrets.
- Apply rate limits, token budgets, and stale-data warnings.
- Provide a clean deterministic fallback when the LLM API or external sheet is unavailable.

## 7. Deployment evolution

Prototype (Days 1–9):
- Local Python / Google Colab notebooks and CLI scripts.
- CSV menu/table datasets and local Markdown policy documents.
- SQLite database for bookings and audit trail.

Pilot (Days 10–12+):
- FastAPI service with authenticated staff approval dashboard.
- Managed database with per-restaurant tenant isolation.
- Background worker for consent-aware booking reminders.
- Automated release-gate pytest suite, monitoring, backups, and secret management.

Production scaling choices should follow real pilot load and outlet feedback.
