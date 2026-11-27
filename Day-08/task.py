"""Day 08: Consent-aware restaurant reminder & feedback messaging with rate limits."""

from __future__ import annotations

import os
import time
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Optional

import requests
from dotenv import load_dotenv

load_dotenv()


class ConsentRequiredError(PermissionError):
    """Raised when attempting outbound guest messaging without opt-in consent."""


class ApprovalRequiredError(PermissionError):
    """Raised when attempting outbound messaging without staff approval."""


class RateLimitExceededError(RuntimeError):
    """Raised when outbound messages exceed the configured per-minute quota."""


@dataclass
class FollowUpRequest:
    enquiry_id: str
    guest_name: str
    consent_status: str
    staff_approved: bool
    message_type: str  # "reminder" | "feedback"
    requested_date: str
    requested_time: str
    recipient_chat_id: Optional[str] = None


class ConsentAwareMessenger:
    """Controlled Telegram/dry-run messenger with consent, approval, and rate-limit checks."""

    def __init__(self, max_per_minute: int = 10, dry_run: bool = True) -> None:
        self.max_per_minute = max_per_minute
        self.dry_run = dry_run
        self._timestamps: Deque[float] = deque()
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")

    def _enforce_rate_limit(self) -> None:
        now = time.monotonic()
        while self._timestamps and (now - self._timestamps[0]) > 60.0:
            self._timestamps.popleft()
        if len(self._timestamps) >= self.max_per_minute:
            raise RateLimitExceededError("Outbound message rate limit exceeded; retry shortly.")
        self._timestamps.append(now)

    @staticmethod
    def draft_message(req: FollowUpRequest) -> str:
        if req.message_type == "reminder":
            return (
                f"Hi {req.guest_name}, this is a gentle reminder from Spice & Ember Bistro for your "
                f"table reservation on {req.requested_date} at {req.requested_time}. "
                f"Reply if you need to adjust your timing!"
            )
        return (
            f"Hi {req.guest_name}, thank you for dining at Spice & Ember Bistro on {req.requested_date}! "
            f"We would love a quick 1-line note on your meal and service."
        )

    def send(self, req: FollowUpRequest) -> Dict[str, str]:
        if req.consent_status != "granted":
            raise ConsentRequiredError(
                f"Blocked message for {req.enquiry_id}: consent_status='{req.consent_status}' (opt-in required)."
            )
        if not req.staff_approved:
            raise ApprovalRequiredError(
                f"Blocked message for {req.enquiry_id}: staff approval is required before sending."
            )

        self._enforce_rate_limit()
        body = self.draft_message(req)

        if self.dry_run or not self.bot_token or not req.recipient_chat_id:
            return {
                "status": "dry_run_logged",
                "enquiry_id": req.enquiry_id,
                "message": body,
            }

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        resp = requests.post(url, json={"chat_id": req.recipient_chat_id, "text": body}, timeout=10)
        resp.raise_for_status()
        return {
            "status": "sent_telegram",
            "enquiry_id": req.enquiry_id,
            "message": body,
        }


def main() -> None:
    messenger = ConsentAwareMessenger(max_per_minute=5, dry_run=True)

    approved_req = FollowUpRequest(
        enquiry_id="ENQ-101",
        guest_name="Ananya",
        consent_status="granted",
        staff_approved=True,
        message_type="reminder",
        requested_date="2026-11-28",
        requested_time="20:00",
    )
    print("Approved send:", messenger.send(approved_req))

    no_consent_req = FollowUpRequest(
        enquiry_id="ENQ-102",
        guest_name="Vikram",
        consent_status="declined",
        staff_approved=True,
        message_type="feedback",
        requested_date="2026-11-27",
        requested_time="19:30",
    )
    try:
        messenger.send(no_consent_req)
    except ConsentRequiredError as exc:
        print("Consent guard worked:", exc)


if __name__ == "__main__":
    main()
