"""Day 04: Typed Pydantic schemas and CSV dataset validation for DineMate AI."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


class MenuItem(BaseModel):
    item_id: str
    name: str
    category: Literal["Starters", "Mains", "Breads", "Desserts", "Beverages"]
    price_inr: int = Field(gt=0)
    dietary_tags: List[str] = Field(default_factory=list)
    allergens: List[str] = Field(default_factory=list)
    spice_level: Literal["mild", "medium", "spicy"]
    is_available: bool
    last_verified_at: datetime
    source_record_id: str

    @field_validator("dietary_tags", "allergens", mode="before")
    @classmethod
    def split_pipe_list(cls, value: object) -> List[str]:
        if isinstance(value, list):
            return value
        if not value or str(value).strip().lower() == "none":
            return []
        return [part.strip().lower() for part in str(value).split("|") if part.strip()]


class TableSlot(BaseModel):
    table_id: str
    zone: Literal["indoor", "patio", "private_dining"]
    capacity: int = Field(ge=1, le=20)
    slot_time: str
    status: Literal["available", "held", "booked"]
    last_verified_at: datetime


class ReservationEnquiry(BaseModel):
    enquiry_id: str
    guest_name: Optional[str] = None
    contact_channel: Literal["web_chat", "telegram", "phone", "walk_in"] = "web_chat"
    consent_status: Literal["granted", "pending", "declined"] = "pending"
    party_size: int = Field(ge=1, le=50)
    requested_date: str
    requested_time: str
    preferred_zone: Optional[Literal["indoor", "patio", "private_dining"]] = None
    dietary_notes: List[str] = Field(default_factory=list)
    occasion: Optional[str] = None
    status: Literal["pending_info", "pending_approval", "confirmed", "declined", "completed"] = "pending_approval"


class InteractionAudit(BaseModel):
    interaction_id: str
    enquiry_id: str
    channel: str
    message_summary: str
    cited_sources: List[str] = Field(default_factory=list)
    staff_approval_status: Literal["pending", "approved", "rejected"] = "pending"
    created_at: datetime


def load_menu_csv(csv_path: Path) -> List[MenuItem]:
    items: List[MenuItem] = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            row["is_available"] = row["is_available"].strip().lower() == "true"
            items.append(MenuItem(**row))
    return items


def load_tables_csv(csv_path: Path) -> List[TableSlot]:
    tables: List[TableSlot] = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tables.append(TableSlot(**row))
    return tables


def main() -> None:
    base_dir = Path(__file__).parent
    menu = load_menu_csv(base_dir / "sample_menu.csv")
    tables = load_tables_csv(base_dir / "sample_tables.csv")

    available_dishes = sum(1 for m in menu if m.is_available)
    available_tables = sum(1 for t in tables if t.status == "available")

    print(f"Validated {len(menu)} menu items ({available_dishes} available).")
    print(f"Validated {len(tables)} table slots ({available_tables} available).")
    sample_enquiry = ReservationEnquiry(
        enquiry_id="ENQ-001",
        guest_name="Rohan",
        party_size=4,
        requested_date="2026-11-28",
        requested_time="20:00",
        preferred_zone="patio",
        dietary_notes=["jain"],
    )
    print("Sample ReservationEnquiry:", sample_enquiry.model_dump_json())


if __name__ == "__main__":
    main()
