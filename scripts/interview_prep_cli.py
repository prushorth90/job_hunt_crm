from __future__ import annotations

import argparse
import json
import os
import sys

import requests


def synthesize_mock_interview(prep_pack: dict) -> str:
    company = prep_pack.get("company")
    application = prep_pack.get("application") or {}
    role = application.get("role_title", "(unknown role)")
    job_desc = (application.get("job_description") or "").strip()
    notes = prep_pack.get("notes", [])
    contacts = prep_pack.get("contacts", [])
    interviews = prep_pack.get("upcoming_interviews", [])
    rag = prep_pack.get("rag_results", [])

    recruiter = next((c for c in contacts if (c.get("role") or "").lower() == "recruiter"), None)

    lines: list[str] = []
    lines.append(f"Mock interview plan for {company} — {role}")
    if recruiter:
        lines.append(f"Recruiter: {recruiter.get('name')} ({recruiter.get('email') or 'no email'})")

    if interviews:
        lines.append("\nUpcoming interview:")
        i0 = interviews[0]
        lines.append(f"- Type: {i0.get('interview_type')} | When: {i0.get('scheduled_at')} | Interviewers: {i0.get('interviewer_names')}")

    if job_desc:
        lines.append("\nRole focus (from job description):")
        lines.append(job_desc)

    if notes:
        lines.append("\nYour notes (latest first):")
        for n in notes[:3]:
            lines.append(f"- {n.get('content')}")

    lines.append("\nTailored technical questions:")
    lines.extend(
        [
            "1) Design a scalable API for a high-traffic travel search experience. Talk through caching, rate limits, and consistency.",
            "2) You have microservices timing out intermittently. How do you debug end-to-end (tracing/metrics/logs) and mitigate?",
            "3) How would you design idempotent, retry-safe message processing for booking events?",
            "4) Explain a production incident you owned. What signals did you watch and what did you change after?",
            "5) Coding: implement an LRU cache or parse/aggregate logs; prioritize correctness + tests.",
        ]
    )

    if rag:
        lines.append("\nCompany tech context (from PDFs):")
        for r in rag[:3]:
            snippet = (r.get("text") or "").strip().replace("\n", " ")
            if len(snippet) > 240:
                snippet = snippet[:240] + "…"
            lines.append(f"- ({r.get('score'):.3f}) {snippet}")

    lines.append("\n30-minute prep sprint:")
    lines.extend(
        [
            "- 10 min: review role + your phone screen notes; pick 2 stories (impact, conflict, learning).",
            "- 10 min: system design outline (APIs, data, scaling, failure modes, observability).",
            "- 10 min: code warm-up (strings + hash map + one medium problem).",
        ]
    )

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Interview Prep Agent (MVP).")
    parser.add_argument("--backend", default="http://localhost:8000", help="FastAPI base URL")
    parser.add_argument("--company", required=True)
    parser.add_argument("--query", default="recent engineering blog highlights")
    args = parser.parse_args()

    resp = requests.post(
        f"{args.backend}/prep",
        json={"company": args.company, "query": args.query, "top_k": 5},
        timeout=60,
    )
    resp.raise_for_status()
    pack = resp.json()

    print(synthesize_mock_interview(pack))

    # Optionally dump raw pack for debugging
    if os.environ.get("DUMP_PREP_PACK"):
        print("\n--- RAW PREP PACK ---")
        print(json.dumps(pack, indent=2))


if __name__ == "__main__":
    main()
