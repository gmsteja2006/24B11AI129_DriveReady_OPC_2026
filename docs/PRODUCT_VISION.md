# DineMate AI — Product Vision

**Working product name:** DineMate AI  
**Positioning:** The AI guest experience and operations co-pilot for independent restaurants  
**Tagline:** Smarter table bookings. Safer menu guidance. Smoother kitchen and floor operations.

## 1. The problem

Independent restaurants, cafes, and boutique dining venues often coordinate table reservations, takeaway/catering enquiries, menu & allergen questions, guest follow-ups, and daily shift summaries through a patchwork of phone calls, WhatsApp/Instagram messages, paper diaries, and spreadsheets.

When these workflows are disconnected, a restaurant can struggle to:
- Respond promptly to reservation and private-dining enquiries during rush hours.
- Give accurate, consistent answers on dish availability, prices, and allergens.
- Track special requests (birthdays, high-chairs, Jain/vegan/gluten-free dietary needs).
- Follow up on unconfirmed bookings or collect post-dining feedback.
- Give managers a clean summary of covers, pending approvals, and popular requests.

These are product hypotheses to validate with real restaurant owners and floor managers, not assumptions that every eatery operates identically.

## 2. Target customer

The initial target segment is independent casual-dining restaurants, boutique cafes, and family-run eateries in India (1–3 outlets).

Primary users:
- Restaurant owner or general manager.
- Front-of-house host / floor manager.
- Takeaway & catering coordinator.
- Chef / kitchen supervisor (for daily 86'd item updates and allergen verification).

The first pilot should focus on one restaurant and a small, clearly defined workflow.

## 3. Product promise

DineMate AI sits alongside the restaurant's existing POS, booking sheet, or messaging workflow and handles repetitive guest-communication and intake work without forcing the restaurant to replace existing systems before seeing value.

The product should:
1. Capture and structure a guest reservation, menu, or catering enquiry.
2. Ask politely for missing booking details (date, time, party size, dietary notes).
3. Check the enquiry against live restaurant menu, allergen matrix, and table capacity data.
4. Prepare a clear, staff-approved reply for the host or manager.
5. Record the booking/enquiry status and follow-up schedule.
6. Summarise pending approvals, expected covers, and shift insights.

## 4. Initial MVP boundary

The first MVP should solve one end-to-end workflow:

**Guest enquiry -> qualification -> menu/table check -> staff-approved reply -> booking/lead log -> confirmation/feedback reminder.**

MVP capabilities:
- English-first conversational guest intake (with common Indian dining terms like Jain, pure-veg, spicy level, takeaway).
- Structured booking/enquiry extraction (guest name, party size, date, time slot, seating area, dietary/allergen flags, contact consent).
- Menu and table availability search from a manager-approved CSV or Google Sheet.
- Grounded answers showing exact dish prices, allergen warnings, and menu freshness timestamp.
- Drafted replies that a human host/manager approves before sending.
- Reservation/enquiry logging and follow-up status tracking.
- A simple daily shift and pending-requests summary.

The first MVP should not:
- Confirm large-group buyouts or collect advance payments autonomously.
- Promise a table or dish availability without checking current approved records.
- Guarantee zero cross-contamination for severe allergies without human kitchen confirmation.
- Send unsolicited promotional messages.
- Store sensitive payment details or unnecessary personal data.

## 5. Product principles

- **Truth over fluency:** never invent dish ingredients, prices, spice levels, allergen safety, or table availability.
- **Allergen fail-safe:** treat severe allergen questions conservatively; flag uncertainty and escalate to staff/chef.
- **Human approval:** external guest confirmations and consequential booking changes require staff approval in the MVP.
- **Traceability:** show which menu row, policy section, or table slot supports an answer.
- **Least privilege:** connect only the menu sheet, booking log, and messaging channel required.
- **Privacy by design:** collect only necessary guest contact details with explicit consent and defined retention.
- **Cost-aware AI:** use deterministic Python for table math, budget/dietary filtering, and validation; reserve LLMs for natural-language understanding and drafting.
- **Useful before broad:** make one restaurant's reservation and menu-enquiry workflow rock-solid before expanding into multi-agent automation.

## 6. Success measures for a pilot

Measure before and after the pilot:
- Median time to qualify and reply to a guest enquiry.
- Percentage of reservation requests captured with complete party/time/dietary fields.
- Reduction in missed enquiries during peak lunch/dinner service.
- Number of stale or inaccurate menu/price answers (target: 0).
- No-show reduction after consent-aware confirmation reminders.
- Staff acceptance rate of AI-drafted guest replies.

Do not claim business impact until it is measured with pilot data.

## 7. Long-term direction

After validating the MVP, DineMate AI may expand into multi-outlet table management, waitlist predictions, kitchen prep-demand forecasts from enquiry trends, supplier/inventory alerts, and loyalty workflows. Each expansion must be supported by customer demand, reliable POS/menu data, and strict safety controls.
