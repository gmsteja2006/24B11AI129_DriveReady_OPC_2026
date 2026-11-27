# Day 11 — Modular Multi-Agent Restaurant Orchestrator

## Objective
Implement Phase 7 modular multi-agent coordination with explicit Pydantic handoff contracts (`AgentRequest`, `AgentResponse`), bounded handoff counts (`max_handoffs=3`), and clean failure isolation:
- `HostReservationAgent`: extracts booking fields & checks table capacity.
- `MenuAllergenAdvisor`: filters dishes safely & attaches kitchen allergen warnings.
- `PolicyKnowledgeAgent`: answers venue/policy questions with citations.
- `ShiftCoordinator`: combines agent outputs into one staff-approval-ready response.

## Run
```bash
python Day-11/task.py
```
