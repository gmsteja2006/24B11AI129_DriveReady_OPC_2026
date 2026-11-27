"""Day 10: FastAPI staff operations dashboard, approval endpoints, and shift cost tracker."""

from __future__ import annotations

import argparse
import importlib.util
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient
from pydantic import BaseModel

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


day07 = _load_module("Day-07/task.py", "day07_task")


@dataclass
class UsageCostTracker:
    """Tracks prompt/completion tokens and estimated INR cost per shift."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    calls: int = 0
    inr_per_1k_tokens: float = 0.05
    events: List[Dict[str, Any]] = field(default_factory=list)

    def record(self, operation: str, prompt_tokens: int, completion_tokens: int) -> None:
        self.prompt_tokens += prompt_tokens
        self.completion_tokens += completion_tokens
        self.calls += 1
        self.events.append({
            "operation": operation,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
        })

    def summary(self) -> Dict[str, Any]:
        total_tokens = self.prompt_tokens + self.completion_tokens
        est_cost_inr = round((total_tokens / 1000.0) * self.inr_per_1k_tokens, 4)
        return {
            "calls": self.calls,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": total_tokens,
            "estimated_cost_inr": est_cost_inr,
        }


class ReviewPayload(BaseModel):
    staff_name: str
    approve: bool


def create_app(db_path: Path | str | None = None) -> FastAPI:
    store = day07.RestaurantStore(db_path or (ROOT_DIR / "Day-07" / "dinemate.db"))
    tracker = UsageCostTracker()
    tracker.record("shift_bootstrap_demo", prompt_tokens=320, completion_tokens=110)

    app = FastAPI(title="DineMate AI Staff Operations API", version="0.1.0")
    app.state.store = store
    app.state.tracker = tracker

    @app.get("/health")
    def health() -> Dict[str, str]:
        return {"status": "ok", "service": "dinemate-staff-dashboard"}

    @app.get("/enquiries")
    def list_enquiries(status: str | None = None) -> Dict[str, Any]:
        items = store.list_enquiries(status=status)
        return {"count": len(items), "enquiries": items}

    @app.post("/enquiries/{enquiry_id}/review")
    def review_enquiry(enquiry_id: str, payload: ReviewPayload) -> Dict[str, str]:
        try:
            new_status = store.review_enquiry(enquiry_id, staff_name=payload.staff_name, approve=payload.approve)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"enquiry_id": enquiry_id, "status": new_status, "reviewed_by": payload.staff_name}

    @app.get("/summary")
    def shift_summary() -> Dict[str, Any]:
        return {
            "shift": store.get_shift_summary(),
            "ai_usage": tracker.summary(),
        }

    @app.get("/dashboard", response_class=HTMLResponse)
    def dashboard_html() -> str:
        pending = store.list_enquiries(status="pending_approval")
        confirmed = store.list_enquiries(status="confirmed")
        usage = tracker.summary()
        rows = "".join(
            f"<li><strong>{e['enquiry_id']}</strong> — {e.get('guest_name') or 'Guest'} "
            f"({e.get('party_size')} pax, {e.get('requested_date')} {e.get('requested_time')}) [{e['status']}]</li>"
            for e in (pending + confirmed)
        )
        return (
            "<html><head><title>DineMate AI Staff Dashboard</title></head>"
            "<body style='font-family:sans-serif;max-width:720px;margin:2rem auto;'>"
            "<h1>DineMate AI — Shift Operations</h1>"
            f"<p>Pending approvals: <strong>{len(pending)}</strong> | Confirmed: <strong>{len(confirmed)}</strong></p>"
            f"<p>AI Usage: {usage['total_tokens']} tokens (~INR {usage['estimated_cost_inr']})</p>"
            f"<ul>{rows or '<li>No enquiries recorded yet.</li>'}</ul>"
            "</body></html>"
        )

    return app


app = create_app()


def run_smoke_demo() -> None:
    temp_db = Path(__file__).with_name("demo_dashboard.db")
    if temp_db.exists():
        temp_db.unlink()
    demo_app = create_app(db_path=temp_db)
    demo_app.state.store.save_enquiry(
        enquiry_id="ENQ-201",
        guest_name="Kabir",
        party_size=6,
        requested_date="2026-11-28",
        requested_time="20:00",
        preferred_zone="indoor",
        dietary_notes=["gluten_free"],
        consent_status="granted",
    )
    client = TestClient(demo_app)
    print("GET /health ->", client.get("/health").json())
    print("GET /enquiries ->", client.get("/enquiries").json()["count"], "record(s)")
    print("POST /enquiries/ENQ-201/review ->", client.post("/enquiries/ENQ-201/review", json={"staff_name": "Manager Dev", "approve": True}).json())
    print("GET /summary ->", client.get("/summary").json())
    if temp_db.exists():
        temp_db.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Day 10 DineMate AI Staff Dashboard")
    parser.add_argument("--serve", action="store_true", help="Launch Uvicorn HTTP server")
    args = parser.parse_args()
    if args.serve:
        import uvicorn

        uvicorn.run(app, host="127.0.0.1", port=8000)
    else:
        run_smoke_demo()
