"""Day 02: Structured prompting, JSON extraction, manual memory, decorators, and error handling."""

from __future__ import annotations

import functools
import json
import os
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, TypeVar

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq

load_dotenv()

F = TypeVar("F", bound=Callable[..., Any])


class InvalidEnquiryError(ValueError):
    """Raised when a guest message is empty or fails basic validation."""


class LLMResponseParseError(RuntimeError):
    """Raised when an LLM output cannot be parsed into valid structured JSON."""


def timed(func: F) -> F:
    """Measure execution latency of a function in milliseconds."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            print(f"[timed] {func.__name__} completed in {elapsed_ms:.1f} ms")

    return wrapper  # type: ignore[return-value]


def retry_on_error(max_attempts: int = 2, delay_seconds: float = 0.2) -> Callable[[F], F]:
    """Retry transient failures up to max_attempts times."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: Optional[Exception] = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except InvalidEnquiryError:
                    raise
                except Exception as exc:  # noqa: BLE001
                    last_exc = exc
                    if attempt < max_attempts:
                        time.sleep(delay_seconds)
            raise RuntimeError(f"{func.__name__} failed after {max_attempts} attempts") from last_exc

        return wrapper  # type: ignore[return-value]

    return decorator


@dataclass
class ManualMemory:
    """Bounded sliding-window conversation memory."""

    max_turns: int = 6
    history: List[Dict[str, str]] = field(default_factory=list)

    def add_turn(self, role: str, content: str) -> None:
        self.history.append({"role": role, "content": content})
        max_messages = self.max_turns * 2
        if len(self.history) > max_messages:
            self.history = self.history[-max_messages:]

    def to_langchain_messages(self) -> List[BaseMessage]:
        messages: List[BaseMessage] = []
        for item in self.history:
            if item["role"] == "user":
                messages.append(HumanMessage(content=item["content"]))
            else:
                messages.append(AIMessage(content=item["content"]))
        return messages

    def summary_text(self) -> str:
        return "\n".join(f"{item['role'].upper()}: {item['content']}" for item in self.history)


EXTRACTION_SYSTEM_PROMPT = """Extract restaurant reservation/enquiry details into strict JSON ONLY.
Required JSON schema:
{
  "intent": "reservation | menu_query | catering | feedback | other",
  "guest_name": string or null,
  "party_size": integer or null,
  "requested_date": string or null,
  "requested_time": string or null,
  "preferred_zone": "indoor | patio | private_dining | null",
  "dietary_tags": array of strings from ["veg", "vegan", "jain", "gluten_free"],
  "allergens": array of strings,
  "missing_fields": array of missing required fields for a reservation
}
Return valid JSON only with no markdown fences.
"""


def _parse_json_safely(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE | re.DOTALL).strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise LLMResponseParseError(f"Could not parse JSON from model output: {cleaned[:120]}") from exc
    if not isinstance(data, dict):
        raise LLMResponseParseError("Extracted JSON root must be an object.")
    return data


def _deterministic_extract(combined_text: str) -> Dict[str, Any]:
    lower = combined_text.lower()

    intent = "other"
    if any(w in lower for w in ("table", "book", "reserv", "guests", "people", "seats")):
        intent = "reservation"
    elif any(w in lower for w in ("menu", "dish", "price", "veg", "jain", "allerg", "gluten")):
        intent = "menu_query"
    elif "cater" in lower:
        intent = "catering"

    party_match = re.search(r"\b(?:for|party of|table for)\s+(\d{1,2})\b|\b(\d{1,2})\s+(?:people|guests|pax)\b", lower)
    party_size = int(party_match.group(1) or party_match.group(2)) if party_match else None

    time_match = re.search(r"\b(\d{1,2}(?::\d{2})?\s*(?:am|pm))\b", lower)
    requested_time = time_match.group(1).upper() if time_match else None

    date_match = re.search(
        r"\b(today|tomorrow|tonight|monday|tuesday|wednesday|thursday|friday|saturday|sunday|\d{4}-\d{2}-\d{2})\b",
        lower,
    )
    requested_date = date_match.group(1) if date_match else None

    preferred_zone: Optional[str] = None
    for zone in ("patio", "indoor", "private_dining", "private dining"):
        if zone in lower:
            preferred_zone = "private_dining" if "private" in zone else zone
            break

    dietary_tags = [tag for tag in ("veg", "vegan", "jain", "gluten_free") if tag.replace("_", " ") in lower or tag in lower]
    allergens = [alg for alg in ("peanut", "nuts", "dairy", "gluten", "shellfish", "soy") if alg in lower]

    name_match = re.search(r"\b(?:(?i:my name is|i am|this is))\s+([A-Z][a-z]{1,20})\b", combined_text)
    guest_name = name_match.group(1) if name_match else None

    missing: List[str] = []
    if intent == "reservation":
        if party_size is None:
            missing.append("party_size")
        if requested_date is None:
            missing.append("requested_date")
        if requested_time is None:
            missing.append("requested_time")

    return {
        "intent": intent,
        "guest_name": guest_name,
        "party_size": party_size,
        "requested_date": requested_date,
        "requested_time": requested_time,
        "preferred_zone": preferred_zone,
        "dietary_tags": dietary_tags,
        "allergens": allergens,
        "missing_fields": missing,
    }


@timed
@retry_on_error(max_attempts=2)
def extract_enquiry_json(user_message: str, memory: ManualMemory) -> Dict[str, Any]:
    """Extract structured enquiry fields using conversation memory and Groq (or offline parser)."""
    if not user_message or not user_message.strip():
        raise InvalidEnquiryError("Guest message cannot be empty.")

    memory.add_turn("user", user_message.strip())
    api_key = os.getenv("GROQ_API_KEY")

    if api_key:
        llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"), temperature=0.0, max_tokens=1024)
        messages: List[BaseMessage] = [SystemMessage(content=EXTRACTION_SYSTEM_PROMPT)]
        messages.extend(memory.to_langchain_messages())
        response = llm.invoke(messages)
        parsed = _parse_json_safely(str(response.content))
    else:
        parsed = _deterministic_extract(memory.summary_text())

    memory.add_turn("assistant", json.dumps(parsed))
    return parsed


def main() -> None:
    memory = ManualMemory(max_turns=4)
    turns = [
        "Hi, I am Ananya. We need a patio table for 5 guests on Saturday.",
        "Make it 8:00 PM, and two of us prefer Jain food with no peanuts.",
    ]
    for msg in turns:
        print(f"\nGuest: {msg}")
        extracted = extract_enquiry_json(msg, memory)
        print("Extracted JSON:", json.dumps(extracted, indent=2))

    try:
        extract_enquiry_json("   ", memory)
    except InvalidEnquiryError as exc:
        print(f"\nHandled validation error cleanly: {exc}")


if __name__ == "__main__":
    main()
