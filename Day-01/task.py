"""Day 01: Basic LLM restaurant concierge chatbot with LangChain and Groq."""

from __future__ import annotations

import argparse
import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

load_dotenv()

RESTAURANT_SYSTEM_PROMPT = """You are DineMate AI, the friendly front-of-house concierge for Spice & Ember Bistro (Bengaluru).
Rules:
1. Be concise, polite, and helpful.
2. Only state facts provided in the prompt context:
   - Hours: Tue-Sun, 12:00 PM to 11:00 PM (Closed Mondays).
   - Cuisine: Modern Indian & Wood-Fired Bistro.
   - Address: Indiranagar 100ft Road, Bengaluru.
3. Never invent menu prices, dish availability, or confirmed table bookings.
4. For severe allergies or bookings of 8+ guests, advise that the restaurant host/kitchen will confirm directly.
"""


class RestaurantConciergeBot:
    """Simple LangChain + Groq concierge chatbot with an offline fallback."""

    def __init__(self, model_name: Optional[str] = None) -> None:
        self.api_key: Optional[str] = os.getenv("GROQ_API_KEY") or None
        self.model_name = model_name or os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
        self.llm: Optional[ChatGroq] = None
        if self.api_key:
            self.llm = ChatGroq(model=self.model_name, temperature=0.2, max_tokens=1024)

    @property
    def mode(self) -> str:
        return "groq-live" if self.llm is not None else "offline-fallback"

    def ask(self, guest_message: str) -> str:
        cleaned = guest_message.strip()
        if not cleaned:
            return "Hello! Welcome to Spice & Ember Bistro. How can I help with hours, menu, or a table enquiry today?"

        if self.llm is not None:
            messages = [
                SystemMessage(content=RESTAURANT_SYSTEM_PROMPT),
                HumanMessage(content=cleaned),
            ]
            response = self.llm.invoke(messages)
            return str(response.content).strip()

        return self._offline_reply(cleaned)

    @staticmethod
    def _offline_reply(text: str) -> str:
        lower = text.lower()
        if any(word in lower for word in ("hour", "open", "timing", "close", "monday")):
            return (
                "Spice & Ember Bistro is open Tuesday to Sunday from 12:00 PM to 11:00 PM "
                "(closed on Mondays). Located on Indiranagar 100ft Road, Bengaluru."
            )
        if any(word in lower for word in ("allerg", "nut", "peanut", "gluten", "jain")):
            return (
                "We take dietary and allergen requests seriously. Please share your specific allergy "
                "or dietary preference; our kitchen team must verify cross-contamination safety before confirming."
            )
        if any(word in lower for word in ("book", "table", "reserv", "seat")):
            return (
                "I would be happy to note a table enquiry! Please share your party size, preferred date, "
                "time slot, and indoor/patio preference so our host can check live table availability."
            )
        return (
            "Welcome to Spice & Ember Bistro (Modern Indian & Wood-Fired Bistro, Indiranagar). "
            "Ask me about opening hours, dietary options, or share details for a table enquiry. "
            "(Running in offline fallback mode; set GROQ_API_KEY in .env for live LLM replies.)"
        )


def run_demo() -> None:
    bot = RestaurantConciergeBot()
    print(f"DineMate AI Day 01 Concierge [mode={bot.mode}]")
    sample_queries = [
        "Are you open on Monday evenings?",
        "I have a severe peanut allergy, can you guarantee zero trace?",
        "We want a table for 4 this Saturday at 8 PM.",
    ]
    for q in sample_queries:
        print(f"\nGuest: {q}")
        print(f"DineMate: {bot.ask(q)}")


def run_interactive() -> None:
    bot = RestaurantConciergeBot()
    print(f"DineMate AI Interactive Concierge [mode={bot.mode}]. Type 'exit' to quit.")
    while True:
        user_input = input("\nGuest> ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        print(f"DineMate> {bot.ask(user_input)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Day 01 Restaurant Concierge Chatbot")
    parser.add_argument("--interactive", action="store_true", help="Start interactive chat loop")
    args = parser.parse_args()
    if args.interactive:
        run_interactive()
    else:
        run_demo()
