"""Day 11: Modular multi-agent restaurant orchestrator with typed contracts and handoff limits."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parent.parent


def _load_module(rel_path: str, module_name: str) -> Any:
    if module_name in sys.modules:
        return sys.modules[module_name]
    path = ROOT_DIR / rel_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


day02 = _load_module("Day-02/task.py", "day02_task")
day04 = _load_module("Day-04/task.py", "day04_task")
day05 = _load_module("Day-05/task.py", "day05_task")
day09 = _load_module("Day-09/task.py", "day09_task")


class AgentRequest(BaseModel):
    request_id: str
    guest_message: str
    extracted: Dict[str, Any] = Field(default_factory=dict)


class AgentResponse(BaseModel):
    agent_name: str
    ok: bool
    summary: str
    citations: List[str] = Field(default_factory=list)
    data: Dict[str, Any] = Field(default_factory=dict)


class HostReservationAgent:
    name = "HostReservationAgent"

    def __init__(self) -> None:
        self.tables = day04.load_tables_csv(ROOT_DIR / "Day-04" / "sample_tables.csv")

    def handle(self, req: AgentRequest) -> AgentResponse:
        party = req.extracted.get("party_size")
        if not party:
            return AgentResponse(
                agent_name=self.name,
                ok=True,
                summary="No party size provided; ask guest for party size, date, and time before checking tables.",
                data={"missing": req.extracted.get("missing_fields", ["party_size"])},
            )
        zone = req.extracted.get("preferred_zone")
        res = day05.find_matching_tables(self.tables, party_size=int(party), preferred_zone=zone)
        if res["escalation_required"]:
            return AgentResponse(
                agent_name=self.name,
                ok=True,
                summary=res["reason"],
                data={"escalation_required": True},
            )
        table_ids = [t.table_id for t in res["matches"]]
        return AgentResponse(
            agent_name=self.name,
            ok=True,
            summary=f"Matching open tables: {', '.join(table_ids) or 'none in exact zone'} (requires host approval).",
            citations=table_ids[:2],
            data={"table_ids": table_ids, "escalation_required": False},
        )


class MenuAllergenAdvisor:
    name = "MenuAllergenAdvisor"

    def __init__(self) -> None:
        self.menu = day04.load_menu_csv(ROOT_DIR / "Day-04" / "sample_menu.csv")

    def handle(self, req: AgentRequest) -> AgentResponse:
        tags = req.extracted.get("dietary_tags") or []
        allergens = req.extracted.get("allergens") or []
        dishes = day05.filter_menu(self.menu, dietary_tags=tags, exclude_allergens=allergens)
        top = dishes[:3]
        citations = [d.item_id for d in top]
        dish_text = ", ".join(f"{d.name} (INR {d.price_inr})" for d in top) or "No dishes matched filters"
        safety = " Kitchen allergen confirmation required." if allergens else ""
        return AgentResponse(
            agent_name=self.name,
            ok=True,
            summary=f"Suitable dishes: {dish_text}.{safety}",
            citations=citations,
            data={"dish_ids": citations},
        )


class PolicyKnowledgeAgent:
    name = "PolicyKnowledgeAgent"

    def __init__(self) -> None:
        self.kb = day09.PolicyKnowledgeBase(day09.load_policy_sections(ROOT_DIR / "Day-09" / "policies.md"))

    def handle(self, req: AgentRequest) -> AgentResponse:
        ans = self.kb.answer(req.guest_message)
        return AgentResponse(
            agent_name=self.name,
            ok=True,
            summary=ans["answer"],
            citations=ans["citations"],
            data={"supported": ans["supported"]},
        )


class RestaurantOrchestrator:
    """Routes guest enquiries across specialised agents with bounded handoffs."""

    def __init__(self, max_handoffs: int = 3) -> None:
        self.max_handoffs = max_handoffs
        self.host_agent = HostReservationAgent()
        self.menu_agent = MenuAllergenAdvisor()
        self.policy_agent = PolicyKnowledgeAgent()

    def process(self, request_id: str, guest_message: str) -> Dict[str, Any]:
        memory = day02.ManualMemory(max_turns=2)
        extracted = day02.extract_enquiry_json(guest_message, memory)
        req = AgentRequest(request_id=request_id, guest_message=guest_message, extracted=extracted)

        lower = guest_message.lower()
        selected_agents: List[Any] = []
        if extracted.get("intent") == "reservation" or extracted.get("party_size"):
            selected_agents.append(self.host_agent)
        if extracted.get("dietary_tags") or extracted.get("allergens") or any(w in lower for w in ("menu", "dish", "food", "jain", "vegan")):
            selected_agents.append(self.menu_agent)
        if any(w in lower for w in ("park", "cake", "hour", "open", "byob", "corkage", "allerg", "wheelchair")):
            selected_agents.append(self.policy_agent)
        if not selected_agents:
            selected_agents.append(self.policy_agent)

        handoffs = selected_agents[: self.max_handoffs]
        responses = [agent.handle(req) for agent in handoffs]

        all_citations: List[str] = []
        for resp in responses:
            all_citations.extend(resp.citations)

        combined_summary = " | ".join(f"[{r.agent_name}] {r.summary}" for r in responses)
        return {
            "request_id": request_id,
            "handoff_count": len(handoffs),
            "requires_staff_approval": True,
            "citations": list(dict.fromkeys(all_citations)),
            "agent_outputs": [r.model_dump() for r in responses],
            "combined_draft": combined_summary,
        }


def main() -> None:
    orchestrator = RestaurantOrchestrator(max_handoffs=3)
    query = "Hi, I am Priya. Table for 4 on the patio at 8:00 PM, Jain options without nuts, and do you have valet parking?"
    result = orchestrator.process("REQ-501", query)
    print(f"Handoffs used: {result['handoff_count']} | Citations: {result['citations']}")
    print("Combined draft:", result["combined_draft"])


if __name__ == "__main__":
    main()
