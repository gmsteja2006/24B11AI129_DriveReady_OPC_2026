"""Day 12: Full A-to-Z DineMate AI capstone pipeline runner."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any, Dict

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
day06 = _load_module("Day-06/task.py", "day06_task")
day07 = _load_module("Day-07/task.py", "day07_task")
day08 = _load_module("Day-08/task.py", "day08_task")
day11 = _load_module("Day-11/task.py", "day11_task")


def run_capstone_flow(db_path: Path | None = None) -> Dict[str, Any]:
    """Execute the complete A-to-Z restaurant enquiry -> approval -> reminder -> summary flow."""
    memory = day02.ManualMemory(max_turns=4)
    enquiry_id = "ENQ-CAP-001"
    guest_msg = "Hi, I am Aarav. Need a patio table for 4 on Saturday at 8:00 PM with Jain nut-free dishes."

    qualified = day06.qualify_enquiry(guest_msg, memory)
    orchestrated = day11.RestaurantOrchestrator().process(enquiry_id, guest_msg)

    store = day07.RestaurantStore(db_path or Path(__file__).with_name("capstone_dinemate.db"))
    extracted = qualified["extracted"]
    store.save_enquiry(
        enquiry_id=enquiry_id,
        guest_name=extracted.get("guest_name") or "Aarav",
        party_size=extracted.get("party_size"),
        requested_date=extracted.get("requested_date"),
        requested_time=extracted.get("requested_time"),
        preferred_zone=extracted.get("preferred_zone"),
        dietary_notes=extracted.get("dietary_tags"),
        consent_status="granted",
        status="pending_approval",
    )
    store.log_interaction(
        interaction_id="INT-CAP-001",
        enquiry_id=enquiry_id,
        channel="web_chat",
        message_summary=qualified["draft_reply"],
        cited_sources=qualified["cited_sources"],
    )

    confirmed_status = store.review_enquiry(enquiry_id, staff_name="Host Rhea", approve=True)

    messenger = day08.ConsentAwareMessenger(dry_run=True)
    reminder_result = messenger.send(
        day08.FollowUpRequest(
            enquiry_id=enquiry_id,
            guest_name="Aarav",
            consent_status="granted",
            staff_approved=True,
            message_type="reminder",
            requested_date=str(extracted.get("requested_date") or "Saturday"),
            requested_time=str(extracted.get("requested_time") or "8:00 PM"),
        )
    )

    return {
        "qualified_status": qualified["status"],
        "requires_staff_approval": qualified["requires_staff_approval"],
        "citations": qualified["cited_sources"],
        "handoff_count": orchestrated["handoff_count"],
        "post_review_status": confirmed_status,
        "reminder": reminder_result,
        "shift_summary": store.get_shift_summary(),
    }


def main() -> None:
    temp_db = Path(__file__).with_name("capstone_dinemate.db")
    if temp_db.exists():
        temp_db.unlink()
    result = run_capstone_flow(db_path=temp_db)
    print("DineMate AI End-to-End Capstone Result:")
    for key, value in result.items():
        print(f"  {key}: {value}")
    if temp_db.exists():
        temp_db.unlink()


if __name__ == "__main__":
    main()
