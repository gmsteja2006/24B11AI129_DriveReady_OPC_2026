"""Day 06: End-to-end reservation and menu enquiry qualification assistant."""

from __future__ import annotations

import importlib.util
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

load_dotenv()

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


REQUIRED_RESERVATION_FIELDS = ("party_size", "requested_date", "requested_time")


def _backfill_relative_date(extracted: Dict[str, Any], guest_message: str) -> None:
    """Fill a missing requested_date from common relative words in the guest message."""
    if extracted.get("requested_date"):
        return
    match = re.search(
        r"\b(today|tonight|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
        guest_message.lower(),
    )
    if match:
        extracted["requested_date"] = match.group(1)


def _normalise_time_slot(raw_time: str | None) -> str | None:
    if not raw_time:
        return None
    cleaned = raw_time.strip().upper().replace(" ", "")
    for fmt in ("%I:%M%p", "%I%p", "%H:%M"):
        try:
            return datetime.strptime(cleaned, fmt).strftime("%H:%M")
        except ValueError:
            continue
    return None


def _safe_text(text: str) -> str:
    """Normalise unicode spaces that break Windows console output."""
    for space in ("\u202f", "\u00a0", "\u2009", "\u2007"):
        text = text.replace(space, " ")
    return text


def qualify_enquiry(
    guest_message: str,
    memory: Any,
    reference_now: datetime | None = None,
) -> Dict[str, Any]:
    """Qualify a guest message, match tables/menu deterministically, and draft a host-approval reply."""
    extracted = day02.extract_enquiry_json(guest_message, memory)
    _backfill_relative_date(extracted, guest_message)
    menu = day04.load_menu_csv(ROOT_DIR / "Day-04" / "sample_menu.csv")
    tables = day04.load_tables_csv(ROOT_DIR / "Day-04" / "sample_tables.csv")

    missing: List[str] = [
        field_name
        for field_name in REQUIRED_RESERVATION_FIELDS
        if field_name in (extracted.get("missing_fields") or []) and not extracted.get(field_name)
    ]
    if extracted.get("intent") == "reservation" and missing:
        friendly = ", ".join(m.replace("_", " ") for m in missing)
        return {
            "status": "needs_clarification",
            "extracted": extracted,
            "missing_fields": missing,
            "cited_sources": [],
            "requires_staff_approval": False,
            "draft_reply": f"Thank you for reaching out to Spice & Ember Bistro! Could you please share your {friendly} so our host can check availability?",
        }

    dietary_tags = extracted.get("dietary_tags") or []
    allergens = extracted.get("allergens") or []
    matching_dishes = day05.filter_menu(
        menu,
        dietary_tags=dietary_tags,
        exclude_allergens=allergens,
        reference_now=reference_now or datetime.fromisoformat("2026-11-27T19:30:00+05:30"),
        fail_on_stale=True,
    )

    party_size = extracted.get("party_size")
    slot_time = _normalise_time_slot(extracted.get("requested_time"))
    table_result = {"matches": [], "escalation_required": False, "reason": None}
    if party_size:
        table_result = day05.find_matching_tables(
            tables,
            party_size=int(party_size),
            preferred_zone=extracted.get("preferred_zone"),
            slot_time=slot_time,
        )

    citations = [d.item_id for d in matching_dishes[:3]] + [t.table_id for t in table_result["matches"][:2]]
    allergen_note = (
        " Note: Our kitchen team will confirm allergen cross-contamination precautions directly."
        if allergens
        else ""
    )

    dish_summary = ", ".join(f"{d.name} (INR {d.price_inr})" for d in matching_dishes[:3]) or "standard menu options"
    if table_result["escalation_required"]:
        table_summary = table_result["reason"]
    elif table_result["matches"]:
        top_table = table_result["matches"][0]
        table_summary = f"Table {top_table.table_id} ({top_table.zone}, capacity {top_table.capacity}) at {top_table.slot_time}"
    else:
        table_summary = "No exact table slot matched; host will check adjacent timings"

    fallback_reply = (
        f"Hello{(' ' + extracted['guest_name']) if extracted.get('guest_name') else ''}! "
        f"We noted your request ({table_summary}). Recommended dishes matching your preferences: {dish_summary}.{allergen_note} "
        f"[Pending host approval before confirmation]"
    )

    if os.getenv("GROQ_API_KEY"):
        llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"), temperature=0.2, max_tokens=1024)
        prompt = (
            "Rewrite the following verified restaurant draft reply warmly and concisely. "
            "CRITICAL RULES: Do NOT say the table is already 'booked' or 'confirmed'; state that the slot is only noted/pending host approval. "
            "Keep all prices, table IDs, allergen warnings, and the pending host approval notice intact:\n\n"
            f"{fallback_reply}"
        )
        polished = str(llm.invoke([SystemMessage(content="You polish verified restaurant drafts."), HumanMessage(content=prompt)]).content).strip()
        draft_reply = polished or fallback_reply
    else:
        draft_reply = fallback_reply

    draft_reply = _safe_text(draft_reply)

    return {
        "status": "pending_approval",
        "extracted": extracted,
        "matching_tables": [t.model_dump() for t in table_result["matches"]],
        "recommended_dishes": [d.model_dump() for d in matching_dishes[:3]],
        "escalation_required": table_result["escalation_required"],
        "cited_sources": citations,
        "requires_staff_approval": True,
        "draft_reply": draft_reply,
    }


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    memory = day02.ManualMemory(max_turns=4)
    print("--- Turn 1: Incomplete enquiry ---")
    r1 = qualify_enquiry("Hi, I want to book a patio table.", memory)
    print("Status:", r1["status"])
    print("Draft:", r1["draft_reply"])

    print("\n--- Turn 2: Complete enquiry ---")
    r2 = qualify_enquiry("For 4 guests tonight at 8:00 PM, Jain options and no nuts please.", memory)
    print("Status:", r2["status"])
    print("Citations:", r2["cited_sources"])
    print("Requires staff approval:", r2["requires_staff_approval"])
    print("Draft:", r2["draft_reply"])


if __name__ == "__main__":
    main()
