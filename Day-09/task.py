"""Day 09: Grounded restaurant policy & FAQ retrieval (TF-IDF RAG + source citations)."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()


@dataclass
class PolicySection:
    section_id: str
    title: str
    body: str


def load_policy_sections(md_path: Path | None = None) -> List[PolicySection]:
    path = md_path or Path(__file__).with_name("policies.md")
    text = path.read_text(encoding="utf-8")
    raw_chunks = re.split(r"\n(?=##\s+)", text)
    sections: List[PolicySection] = []
    for chunk in raw_chunks:
        lines = [ln.strip() for ln in chunk.strip().splitlines() if ln.strip()]
        if not lines or not lines[0].startswith("## "):
            continue
        title = lines[0].lstrip("# ").strip()
        body = " ".join(lines[1:])
        sections.append(PolicySection(section_id=f"POL-{len(sections) + 1:02d}", title=title, body=body))
    return sections


class PolicyKnowledgeBase:
    """TF-IDF retriever over official restaurant policy sections with abstention."""

    def __init__(self, sections: List[PolicySection], min_score: float = 0.12) -> None:
        self.sections = sections
        self.min_score = min_score
        self.vectorizer = TfidfVectorizer(stop_words="english")
        corpus = [f"{s.title} {s.body}" for s in sections]
        self.matrix = self.vectorizer.fit_transform(corpus)

    def retrieve(self, query: str, top_k: int = 2) -> List[Dict[str, Any]]:
        q_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self.matrix).flatten()
        ranked_indices = scores.argsort()[::-1][:top_k]
        hits: List[Dict[str, Any]] = []
        for idx in ranked_indices:
            score = float(scores[idx])
            if score >= self.min_score:
                sec = self.sections[int(idx)]
                hits.append({
                    "section_id": sec.section_id,
                    "title": sec.title,
                    "body": sec.body,
                    "score": round(score, 3),
                })
        return hits

    def answer(self, query: str) -> Dict[str, Any]:
        hits = self.retrieve(query, top_k=2)
        if not hits:
            return {
                "supported": False,
                "citations": [],
                "answer": (
                    "I could not find an official Spice & Ember Bistro policy covering that question. "
                    "Please check with our restaurant manager directly."
                ),
            }

        citations = [f"{h['section_id']} ({h['title']})" for h in hits]
        context = "\n".join(f"[{h['section_id']}] {h['title']}: {h['body']}" for h in hits)

        if os.getenv("GROQ_API_KEY"):
            llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"), temperature=0.0, max_tokens=1024)
            prompt = (
                "Answer the guest question using ONLY the policy excerpts below. Cite the section IDs (e.g. POL-02). "
                "If the excerpts do not answer the question, state that clearly.\n\n"
                f"Policy excerpts:\n{context}\n\nQuestion: {query}"
            )
            reply = str(llm.invoke([SystemMessage(content="You are a grounded policy assistant."), HumanMessage(content=prompt)]).content).strip()
        else:
            top = hits[0]
            reply = f"{top['body']} [Source: {top['section_id']} - {top['title']}]"

        return {
            "supported": True,
            "citations": citations,
            "hits": hits,
            "answer": reply,
        }


def main() -> None:
    kb = PolicyKnowledgeBase(load_policy_sections())
    queries = [
        "Can we bring our own birthday cake or wine?",
        "Is valet parking available and wheelchair accessible?",
        "Do you offer helicopter landing pads on the roof?",
    ]
    for q in queries:
        res = kb.answer(q)
        print(f"\nQ: {q}")
        print(f"Supported={res['supported']} Citations={res['citations']}")
        print(f"A: {res['answer']}")


if __name__ == "__main__":
    main()
