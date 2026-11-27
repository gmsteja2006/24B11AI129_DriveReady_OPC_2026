"""Day 07: SQLite reservation, enquiry, approval queue, and audit logging store."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional


class RestaurantStore:
    """SQLite persistence layer for enquiries, host approvals, and interaction audits."""

    def __init__(self, db_path: Path | str = Path(__file__).with_name("dinemate.db")) -> None:
        self.db_path = Path(db_path)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS enquiries (
                    enquiry_id TEXT PRIMARY KEY,
                    guest_name TEXT,
                    contact_channel TEXT NOT NULL,
                    consent_status TEXT NOT NULL,
                    party_size INTEGER,
                    requested_date TEXT,
                    requested_time TEXT,
                    preferred_zone TEXT,
                    dietary_notes TEXT NOT NULL,
                    status TEXT NOT NULL,
                    assigned_staff TEXT,
                    next_follow_up_at TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS interaction_audits (
                    interaction_id TEXT PRIMARY KEY,
                    enquiry_id TEXT NOT NULL,
                    channel TEXT NOT NULL,
                    message_summary TEXT NOT NULL,
                    cited_sources TEXT NOT NULL,
                    staff_approval_status TEXT NOT NULL,
                    approved_by TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (enquiry_id) REFERENCES enquiries(enquiry_id)
                );
                """
            )

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def save_enquiry(
        self,
        enquiry_id: str,
        guest_name: Optional[str],
        party_size: Optional[int],
        requested_date: Optional[str],
        requested_time: Optional[str],
        preferred_zone: Optional[str] = None,
        dietary_notes: Optional[List[str]] = None,
        contact_channel: str = "web_chat",
        consent_status: str = "pending",
        status: str = "pending_approval",
        next_follow_up_at: Optional[str] = None,
    ) -> None:
        now = self._now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO enquiries (
                    enquiry_id, guest_name, contact_channel, consent_status, party_size,
                    requested_date, requested_time, preferred_zone, dietary_notes,
                    status, assigned_staff, next_follow_up_at, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, ?)
                ON CONFLICT(enquiry_id) DO UPDATE SET
                    guest_name=excluded.guest_name,
                    party_size=excluded.party_size,
                    requested_date=excluded.requested_date,
                    requested_time=excluded.requested_time,
                    preferred_zone=excluded.preferred_zone,
                    dietary_notes=excluded.dietary_notes,
                    status=excluded.status,
                    updated_at=excluded.updated_at
                """,
                (
                    enquiry_id,
                    guest_name,
                    contact_channel,
                    consent_status,
                    party_size,
                    requested_date,
                    requested_time,
                    preferred_zone,
                    json.dumps(dietary_notes or []),
                    status,
                    next_follow_up_at,
                    now,
                    now,
                ),
            )

    def log_interaction(
        self,
        interaction_id: str,
        enquiry_id: str,
        channel: str,
        message_summary: str,
        cited_sources: List[str],
        staff_approval_status: str = "pending",
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO interaction_audits (
                    interaction_id, enquiry_id, channel, message_summary,
                    cited_sources, staff_approval_status, approved_by, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, NULL, ?)
                """,
                (
                    interaction_id,
                    enquiry_id,
                    channel,
                    message_summary,
                    json.dumps(cited_sources),
                    staff_approval_status,
                    self._now_iso(),
                ),
            )

    def review_enquiry(self, enquiry_id: str, staff_name: str, approve: bool) -> str:
        if not staff_name.strip():
            raise ValueError("staff_name is required for auditability.")
        new_status = "confirmed" if approve else "declined"
        audit_status = "approved" if approve else "rejected"
        now = self._now_iso()
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE enquiries SET status=?, assigned_staff=?, updated_at=? WHERE enquiry_id=?",
                (new_status, staff_name, now, enquiry_id),
            )
            if cur.rowcount == 0:
                raise KeyError(f"Unknown enquiry_id: {enquiry_id}")
            conn.execute(
                "UPDATE interaction_audits SET staff_approval_status=?, approved_by=? WHERE enquiry_id=?",
                (audit_status, staff_name, enquiry_id),
            )
        return new_status

    def list_enquiries(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            if status:
                rows = conn.execute("SELECT * FROM enquiries WHERE status=? ORDER BY created_at DESC", (status,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM enquiries ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]

    def get_shift_summary(self) -> Dict[str, Any]:
        with self._connect() as conn:
            rows = conn.execute("SELECT status, COALESCE(SUM(party_size), 0) AS covers, COUNT(*) AS cnt FROM enquiries GROUP BY status").fetchall()
        summary = {r["status"]: {"count": r["cnt"], "covers": r["covers"]} for r in rows}
        return {"by_status": summary}


def main() -> None:
    store = RestaurantStore()
    store.save_enquiry(
        enquiry_id="ENQ-101",
        guest_name="Ananya",
        party_size=4,
        requested_date="2026-11-28",
        requested_time="20:00",
        preferred_zone="patio",
        dietary_notes=["jain", "no_nuts"],
        consent_status="granted",
    )
    store.log_interaction(
        interaction_id="INT-101",
        enquiry_id="ENQ-101",
        channel="web_chat",
        message_summary="Drafted patio table T-03 + Jain nut-free options.",
        cited_sources=["T-03", "M-02", "M-09"],
    )
    print("Pending approvals:", len(store.list_enquiries(status="pending_approval")))
    new_status = store.review_enquiry("ENQ-101", staff_name="Host Meera", approve=True)
    print("After staff review -> status:", new_status)
    print("Shift summary:", store.get_shift_summary())


if __name__ == "__main__":
    main()
