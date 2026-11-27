# DineMate AI — Business Model

## 1. Customer segment

Initial segment: independent full-service restaurants, neighbourhood cafes, and small hospitality groups (1–3 outlets) in India.

Likely buyer: restaurant owner or managing partner.  
Daily users: floor hosts, restaurant managers, and takeaway/catering coordinators.

## 2. Customer value

DineMate AI aims to reduce manual effort and lost covers in:
- Capturing and qualifying table reservation and private-dining enquiries 24/7.
- Answering repetitive menu, pricing, hours, parking, and dietary questions accurately.
- Drafting polite, consistent guest replies for quick one-click staff approval.
- Logging reservations, special occasions, and follow-up reminders.
- Producing daily shift briefings of expected covers and pending requests.

The value proposition must be tested through restaurant owner interviews and a live single-outlet pilot.

## 3. Revenue model hypotheses

Potential revenue streams:
1. Monthly per-outlet SaaS subscription.
2. One-time onboarding, menu/allergen sheet digitisation, and FAQ setup fee.
3. Higher-tier plans for multi-outlet groups, analytics, and automated messaging volume.
4. Paid custom POS or table-management integrations after the core product is reliable.

No fixed pricing is committed at this stage. Pricing should be validated through interviews, willingness-to-pay tests, support overhead, LLM/messaging API costs, and measured pilot ROI (recovered bookings + staff hours saved).

## 4. Go-to-market approach

1. Interview 5–10 independent restaurant owners and floor managers.
2. Shadow peak-hour enquiry handling (phone, WhatsApp, Instagram DMs, walk-in lists).
3. Select the single most painful recurring bottleneck (typically reservation + menu enquiry intake).
4. Build a small prototype around that workflow using sample or explicitly authorised menu data.
5. Pilot with one partner restaurant using controlled menu/table sheets.
6. Measure response time, enquiry completeness, no-show rate, and menu-accuracy errors.
7. Iterate before charging or onboarding additional outlets.

## 5. Cost considerations

Operating costs may include:
- LLM API usage (Groq / Gemini / OpenAI tokens).
- Lightweight API hosting and SQLite/PostgreSQL database storage.
- Messaging-provider charges (Telegram prototype free; WhatsApp Business API template fees later).
- Data backup, monitoring, and alert tooling.
- Customer onboarding and menu-update support.
- Privacy and compliance work.

Use ordinary Python code for exact calculations (covers, bills, capacity checks, filtering, scheduling) and reserve LLM calls strictly for language understanding and response drafting.

## 6. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Wrong allergen or dietary advice | Deterministic allergen tag checks + mandatory kitchen escalation warning |
| Out-of-stock (86'd) dish promised | Read live approved menu sheet, show `last_verified_at`, fail closed when stale |
| Double-booked tables | Deterministic capacity/slot validation + mandatory host approval before confirming |
| Unwanted guest spam | Explicit opt-in consent status + human approval gate on outbound messages |
| API cost spikes during rush | Token caps, deterministic pre-filtering, prompt caching, usage cost tracking |
| Staff resistance during busy service | Keep approval UI minimal (one-screen queue) and fit existing sheet/chat habits |
| Guest data exposure | Minimise PII collected, restrict access, enforce retention and deletion rules |

## 7. OPC readiness

The product concept is suitable for exploration as a One Person Company (OPC) venture, while formal company registration, trademark checks, FSSAI/consumer-protection disclaimers, privacy policies, and service agreements require professional verification prior to commercial launch.
