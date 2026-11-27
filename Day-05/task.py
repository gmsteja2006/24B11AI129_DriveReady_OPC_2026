"""Day 05: Deterministic menu, allergen, freshness, table-matching, and pricing engine."""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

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


day04 = _load_module("Day-04/task.py", "day04_task")
MenuItem = day04.MenuItem
TableSlot = day04.TableSlot


class StaleDataError(RuntimeError):
    """Raised when inventory/menu records exceed the allowed freshness threshold."""


def check_freshness(
    verified_at: datetime,
    reference_now: Optional[datetime] = None,
    max_age_hours: int = 24,
) -> bool:
    """Return True if verified_at is within max_age_hours of reference_now."""
    now = reference_now or datetime.now(timezone.utc)
    if verified_at.tzinfo is None:
        verified_at = verified_at.replace(tzinfo=timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return (now - verified_at) <= timedelta(hours=max_age_hours)


def filter_menu(
    items: Sequence[Any],
    category: Optional[str] = None,
    dietary_tags: Optional[Sequence[str]] = None,
    exclude_allergens: Optional[Sequence[str]] = None,
    max_price_inr: Optional[int] = None,
    only_available: bool = True,
    reference_now: Optional[datetime] = None,
    max_age_hours: int = 48,
    fail_on_stale: bool = False,
) -> List[Any]:
    """Deterministically filter menu items by availability, diet, allergens, category, and price."""
    req_tags = {t.strip().lower() for t in (dietary_tags or []) if t.strip()}
    blocked_allergens = {a.strip().lower() for a in (exclude_allergens or []) if a.strip()}
    results: List[Any] = []

    for item in items:
        if fail_on_stale and not check_freshness(item.last_verified_at, reference_now=reference_now, max_age_hours=max_age_hours):
            raise StaleDataError(f"Menu item {item.item_id} ({item.name}) is stale (verified {item.last_verified_at}).")
        if only_available and not item.is_available:
            continue
        if category and item.category.lower() != category.strip().lower():
            continue
        if max_price_inr is not None and item.price_inr > max_price_inr:
            continue
        if req_tags and not req_tags.issubset({t.lower() for t in item.dietary_tags}):
            continue
        if blocked_allergens and blocked_allergens.intersection({a.lower() for a in item.allergens}):
            continue
        results.append(item)

    return sorted(results, key=lambda x: x.price_inr)


def find_matching_tables(
    tables: Sequence[Any],
    party_size: int,
    preferred_zone: Optional[str] = None,
    slot_time: Optional[str] = None,
) -> Dict[str, Any]:
    """Find best-fit available tables or flag manager escalation for large parties."""
    if party_size <= 0:
        raise ValueError("party_size must be >= 1")
    if party_size > 10:
        return {
            "matches": [],
            "escalation_required": True,
            "reason": "Parties larger than 10 guests require manager approval for private dining setup.",
        }

    zone = preferred_zone.strip().lower() if preferred_zone else None
    matches = [
        t
        for t in tables
        if t.status == "available"
        and t.capacity >= party_size
        and (zone is None or t.zone.lower() == zone)
        and (slot_time is None or t.slot_time == slot_time)
    ]
    matches.sort(key=lambda t: (t.capacity, t.slot_time))
    return {
        "matches": matches,
        "escalation_required": False,
        "reason": None if matches else "No available table matches the exact requested zone/slot.",
    }


def calculate_order_estimate(
    items: Sequence[Any],
    item_ids: Sequence[str],
    gst_rate: float = 0.05,
) -> Dict[str, Any]:
    """Calculate exact subtotal, GST, and total in INR for available menu items."""
    by_id = {item.item_id: item for item in items}
    line_items = []
    subtotal = 0

    for item_id in item_ids:
        item = by_id.get(item_id)
        if item is None:
            raise ValueError(f"Unknown menu item_id: {item_id}")
        if not item.is_available:
            raise ValueError(f"Item {item_id} ({item.name}) is currently unavailable.")
        subtotal += item.price_inr
        line_items.append({"item_id": item.item_id, "name": item.name, "price_inr": item.price_inr})

    gst_inr = round(subtotal * gst_rate, 2)
    total_inr = round(subtotal + gst_inr, 2)
    return {
        "line_items": line_items,
        "subtotal_inr": subtotal,
        "gst_inr": gst_inr,
        "total_inr": total_inr,
    }


def main() -> None:
    menu = day04.load_menu_csv(ROOT_DIR / "Day-04" / "sample_menu.csv")
    tables = day04.load_tables_csv(ROOT_DIR / "Day-04" / "sample_tables.csv")
    ref_now = datetime.fromisoformat("2026-11-27T19:30:00+05:30")

    jain_no_nuts = filter_menu(
        menu,
        dietary_tags=["jain"],
        exclude_allergens=["nuts"],
        reference_now=ref_now,
        fail_on_stale=True,
    )
    print("Available Jain, nut-free dishes:")
    for dish in jain_no_nuts:
        print(f"  - [{dish.item_id}] {dish.name}: INR {dish.price_inr} (source={dish.source_record_id})")

    table_res = find_matching_tables(tables, party_size=4, preferred_zone="patio", slot_time="20:00")
    print("\nMatching patio tables for 4 at 20:00:", [t.table_id for t in table_res["matches"]])

    bill = calculate_order_estimate(menu, ["M-02", "M-09", "M-13"])
    print("\nSample estimate (INR):", bill)


if __name__ == "__main__":
    main()
