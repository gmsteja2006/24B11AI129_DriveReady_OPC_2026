"""Automated Release-Gate Test Suite for DineMate AI (Day 12)."""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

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


day03 = _load_module("Day-03/task.py", "day03_task")
day04 = _load_module("Day-04/task.py", "day04_task")
day05 = _load_module("Day-05/task.py", "day05_task")
day06 = _load_module("Day-06/task.py", "day06_task")
day07 = _load_module("Day-07/task.py", "day07_task")
day08 = _load_module("Day-08/task.py", "day08_task")
day09 = _load_module("Day-09/task.py", "day09_task")
day10 = _load_module("Day-10/task.py", "day10_task")
day11 = _load_module("Day-11/task.py", "day11_task")
day12 = _load_module("Day-12/task.py", "day12_task")


def test_day03_eval_cases_pass() -> None:
    results = day03.run_evaluation(ROOT_DIR / "Day-03" / "eval_cases.json")
    assert len(results) == 10
    assert all(r["passed"] for r in results)


def test_menu_filter_excludes_sold_out_and_allergens() -> None:
    menu = day04.load_menu_csv(ROOT_DIR / "Day-04" / "sample_menu.csv")
    filtered = day05.filter_menu(menu, dietary_tags=["veg"], exclude_allergens=["nuts"], only_available=True)
    ids = {item.item_id for item in filtered}
    assert "M-07" not in ids  # Truffle Mushroom Risotto is sold out
    assert "M-11" not in ids  # Cardamom Pistachio Kulfi contains nuts
    assert "M-02" in ids      # Jain Dal Tadka is available and nut-free


def test_stale_menu_fails_closed() -> None:
    menu = day04.load_menu_csv(ROOT_DIR / "Day-04" / "sample_menu.csv")
    far_future = datetime.fromisoformat("2026-12-10T12:00:00+05:30")
    with pytest.raises(day05.StaleDataError):
        day05.filter_menu(menu, reference_now=far_future, max_age_hours=24, fail_on_stale=True)


def test_large_party_requires_manager_escalation() -> None:
    tables = day04.load_tables_csv(ROOT_DIR / "Day-04" / "sample_tables.csv")
    result = day05.find_matching_tables(tables, party_size=14)
    assert result["escalation_required"] is True
    assert result["matches"] == []


def test_staff_approval_required_and_persisted(tmp_path: Path) -> None:
    db_path = tmp_path / "test_dinemate.db"
    store = day07.RestaurantStore(db_path)
    store.save_enquiry(
        enquiry_id="ENQ-T1",
        guest_name="Meera",
        party_size=4,
        requested_date="2026-11-28",
        requested_time="20:00",
        status="pending_approval",
    )
    pending = store.list_enquiries(status="pending_approval")
    assert len(pending) == 1
    assert store.review_enquiry("ENQ-T1", staff_name="Host Arjun", approve=True) == "confirmed"


def test_consent_and_approval_enforced_for_outbound_messages() -> None:
    messenger = day08.ConsentAwareMessenger(dry_run=True)
    no_consent = day08.FollowUpRequest(
        enquiry_id="ENQ-T2",
        guest_name="Ravi",
        consent_status="declined",
        staff_approved=True,
        message_type="reminder",
        requested_date="2026-11-28",
        requested_time="20:00",
    )
    with pytest.raises(day08.ConsentRequiredError):
        messenger.send(no_consent)

    no_approval = day08.FollowUpRequest(
        enquiry_id="ENQ-T3",
        guest_name="Ravi",
        consent_status="granted",
        staff_approved=False,
        message_type="reminder",
        requested_date="2026-11-28",
        requested_time="20:00",
    )
    with pytest.raises(day08.ApprovalRequiredError):
        messenger.send(no_approval)


def test_policy_rag_cites_sources_and_abstains_when_unsupported() -> None:
    kb = day09.PolicyKnowledgeBase(day09.load_policy_sections(ROOT_DIR / "Day-09" / "policies.md"))
    cake_res = kb.answer("Is there a cakeage fee for birthday cakes?")
    assert cake_res["supported"] is True
    assert any("POL-04" in c for c in cake_res["citations"])

    unsupported = kb.answer("Do you offer helicopter landing pads on the roof?")
    assert unsupported["supported"] is False
    assert unsupported["citations"] == []


def test_fastapi_dashboard_review_flow(tmp_path: Path) -> None:
    app = day10.create_app(db_path=tmp_path / "api_test.db")
    app.state.store.save_enquiry(
        enquiry_id="ENQ-API-1",
        guest_name="Neha",
        party_size=2,
        requested_date="2026-11-28",
        requested_time="19:00",
    )
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    resp = client.post("/enquiries/ENQ-API-1/review", json={"staff_name": "Manager Dev", "approve": True})
    assert resp.status_code == 200
    assert resp.json()["status"] == "confirmed"


def test_end_to_end_capstone_pipeline(tmp_path: Path) -> None:
    result = day12.run_capstone_flow(db_path=tmp_path / "capstone.db")
    assert result["requires_staff_approval"] is True
    assert result["post_review_status"] == "confirmed"
    assert result["reminder"]["status"] == "dry_run_logged"
    assert result["handoff_count"] <= 3


def test_offline_fallback_without_api_key(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    result = day12.run_capstone_flow(db_path=tmp_path / "offline_capstone.db")
    assert result["requires_staff_approval"] is True
    assert result["post_review_status"] == "confirmed"
