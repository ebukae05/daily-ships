"""Triage each ticket in evals/cases.jsonl with Claude and write results.jsonl.

The model sees only the ticket text, never the hand labels.
"""
import json
import sys
from pathlib import Path
from typing import Literal

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

MODEL = "claude-haiku-5-5"
HERE = Path(__file__).parent
CASES = HERE / "evals" / "cases.jsonl"
RESULTS = HERE / "results.jsonl"

SYSTEM = """You triage support tickets for a B2B software product used by law and professional-services firms.
For each ticket, give a one-sentence reason first, then a category and an urgency.

Categories:
- security: unauthorized access, data exposure, suspicious activity, vulnerability reports
- data_reporting: data in the product is wrong, missing, or duplicated (reports, dashboards, exports, imports)
- how_to: questions about using or configuring the product; nothing is broken
- bug_outage: the software itself misbehaves: errors, crashes, login failures, pages down, slow

Boundary rules:
- Data values are correct but displayed wrong -> bug_outage
- Requests for security documents (SOC 2, encryption info) -> how_to (nothing is wrong)

Urgency (judge by impact, not by category):
- high: a client is down or many users are blocked; active breach; data loss. Act now.
- medium: one feature or user blocked with a workaround; vulnerability report; wrong data. Fix same day.
- low: questions, cosmetic issues, requests. No one is blocked, how_to questions are low unless a whole team is blocked right now; for how_to
tickets, a deadline alone does not raise urgency. This does not apply to security:
an unrecognized sign-in is at least medium."""


class Triage(BaseModel):
    reason: str
    category: Literal["security", "data_reporting", "how_to", "bug_outage"]
    urgency: Literal["high", "medium", "low"]


def triage(client: anthropic.Anthropic, ticket: str) -> Triage:
    response = client.messages.parse(
        model=MODEL,
        max_tokens=4096,
        system=SYSTEM,
        output_config={"effort": "low"},
        messages=[{"role": "user", "content": ticket}],
        output_format=Triage,
    )
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"stop_reason={response.stop_reason}")
    if response.parsed_output is None:
        raise RuntimeError("no parsed output")
    return response.parsed_output


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv()
    client = anthropic.Anthropic()

    cases = [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line.strip()]
    valid = 0
    with RESULTS.open("w", encoding="utf-8") as out:
        for case in cases:
            tid = case["ticket_id"]
            try:
                t = triage(client, case["ticket"])
                row = {"ticket_id": tid, "reason": t.reason, "category": t.category, "urgency": t.urgency}
                valid += 1
                print(f"{tid} → {t.category} / {t.urgency}")
            except Exception as e:  # keep going; score.py counts these as invalid
                row = {"ticket_id": tid, "error": f"{type(e).__name__}: {e}"}
                print(f"{tid} → ERROR: {row['error']}")
            out.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Done: {valid}/{len(cases)} valid")


if __name__ == "__main__":
    main()
