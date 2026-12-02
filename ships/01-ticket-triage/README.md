# Support Ticket Triage with an LLM

Classifies incoming support tickets by **category** (which team owns it) and **urgency** (how fast
someone has to act), with a one-sentence reason. Every output is schema-validated JSON, and a
hand-labeled eval set measures how often it gets the answer right.

| Metric | Target | Result |
| --- | --- | --- |
| Valid JSON matching the schema | 20/20 | **20/20** |
| Category accuracy | ≥ 18/20 | **20/20** |
| Urgency accuracy | ≥ 19/20 | **19–20/20** (one borderline ticket flips between runs) |
| Urgent tickets caught (high-urgency recall) | 7/7 | **7/7** |

Model: `claude-haiku-5-5`, the cheapest current Claude model, with effort set to low.

---

## The problem

This project is based on a published case study of **Aderant**, a legal-software company
([source](https://www.zenml.io/llmops-database/governed-ai-ticket-triage-and-operational-knowledge-enrichment)).
Their 38-person support engineering team serves 268 clients, and engineers spent **15–25 minutes per
ticket** working out what a ticket was about and which queue it belonged in, before any actual fixing.

The first step in that work is reading a ticket and deciding *what kind of problem is this and how
bad is it*. Because that step is pure judgment over text, a language model is a good fit, provided you
can prove it gets the judgment right.

**In scope:** take one ticket's text and return `{reason, category, urgency}` as valid JSON, and
measure the accuracy.
**Out of scope (for now):** routing the ticket to a real queue, reading client environments or
runbooks, and handing low-confidence tickets to a human.

---

## Architecture

```mermaid
flowchart LR
    A[evals/cases.jsonl<br/>ticket text + my labels] -->|ticket text only| B[triage.py]
    B -->|system prompt with<br/>category + urgency rules| C[Claude Haiku 5.5<br/>structured output]
    C -->|JSON constrained<br/>to schema| D[Pydantic validation<br/>+ stop_reason check]
    D --> E[results.jsonl]
    A -->|labels| F[score.py]
    E --> F
    F --> G[accuracy report<br/>+ every miss with the model's reason]
```

Data flows one way. The model only ever sees the ticket text. The labels live in the same file but
are read only by `score.py`, so the model cannot be graded on answers it was shown.

```
ships/01-ticket-triage/
├── triage.py            # runs the model over every ticket and writes results.jsonl
├── score.py             # compares results.jsonl to the labels and prints metrics and misses
├── results.jsonl        # the model's latest answers (one line per ticket)
├── evals/cases.jsonl    # 20 hand-written, hand-labeled tickets
└── SHIP.md              # brief written before any code, plus the eval log and retrospective
```

### Output schema

```json
{"ticket_id": "t04",
 "reason": "All users at the firm are locked out with a server error, so the whole office is down.",
 "category": "bug_outage",
 "urgency": "high"}
```

| Category | Meaning |
| --- | --- |
| `security` | unauthorized access, data exposure, suspicious activity, vulnerability reports |
| `data_reporting` | data in the product is wrong, missing or duplicated |
| `how_to` | questions about using or configuring the product; nothing is broken |
| `bug_outage` | the software misbehaves: errors, crashes, login failures, downtime, slowness |

| Urgency | Meaning |
| --- | --- |
| `high` | a client is down or many users are blocked; active breach; data loss. Act now. |
| `medium` | one feature or user blocked with a workaround; vulnerability report; wrong data. Same day. |
| `low` | questions, cosmetic issues, requests. No one is blocked. |

---

## Engineering decisions

**1. Write the spec and the eval before writing any code.**
The categories, the urgency rules, the acceptance thresholds and the 20 labeled tickets were all
committed before `triage.py` existed (see the git history and `SHIP.md`). That way "does it work?"
has an answer fixed in advance, and the thresholds can't drift to fit whatever the model produces.

**2. Use constrained decoding, then validate anyway.**
The call uses the API's native structured outputs (`client.messages.parse` with a Pydantic model),
so the model *cannot* emit a category outside the four enums. The Pydantic model is the single
source of truth for the schema. I also check `stop_reason`, because a response that was cut off by
`max_tokens` or refused should count as a failure, not be silently parsed.

**3. Put the reason before the labels.**
`reason` is the first field in the schema, so the model writes its justification before it commits
to a category and urgency. It also makes every miss easy to debug: `score.py` prints the model's
reason next to each wrong answer.

**4. Judge urgency by impact, not by category.**
A security ticket is not automatically urgent, and a how-to question can be urgent if a whole team is
blocked mid-migration. Keeping urgency independent of category is what lets the tool flag
"high-urgency how-to" (t03) and "medium-urgency security" (t05) correctly.

**5. Write explicit boundary rules for the cases that are actually ambiguous.**
Two rules in the prompt exist because the categories overlap:
- correct data displayed wrong → `bug_outage`, not `data_reporting`
- a request for security documents (SOC 2, pen test summary) → `how_to`, because nothing is wrong

**6. Weight the metrics by business cost.**
A ticket in the wrong queue causes a delay, but a missed urgent ticket can mean a client stays down
or a breach goes unhandled. So urgent recall has to be **100%**, while category accuracy is allowed
to be 90%.

**7. Start with the cheapest model and only upgrade if the eval demands it.**
Haiku 5.5 at low effort already passes every criterion, so a larger model would add cost and latency
without an improvement anyone could measure.

**8. Make failures visible but non-fatal.**
If one ticket errors (API failure, validation error, refusal), `triage.py` records
`{"ticket_id", "error"}` and keeps going. `score.py` counts that as invalid instead of crashing, so
one bad ticket can't hide the results for the other 19.

---

## Evaluation

**Eval set:** 20 tickets I wrote and labeled by hand, balanced across classes (categories 6/5/5/4,
urgency 7 high / 7 medium / 6 low). Five are deliberately tricky, for example:

- **t03:** a how-to question that is *high* urgency because a whole team is blocked during a migration
- **t18:** a "$2M deal closes Friday" request for a SOC 2 report: high pressure, but nothing is broken, so `how_to` / `low`
- **t20:** a sign-in from a new device that is "probably the CFO": `security` / `medium`, despite "not urgent"

**Iteration log** (one change at a time):

| Step | Change | Urgency | Notes |
| --- | --- | --- | --- |
| Baseline | prompt from the spec | 17/20 | 2 misses were *label* errors: my labels for t16 and t20 contradicted my own written rules |
| Label fix | corrected t16, t20 labels | 19/20 | the only remaining miss was t18 (a deadline pushed a how-to ticket up to medium) |
| Prompt v2 | "how_to is low unless a team is blocked; a deadline alone doesn't raise urgency" | 19/20 | fixed t18 but broke t20 (the model applied it to security) |
| Prompt v3 | scoped the rule: "doesn't apply to security; an unrecognized sign-in is at least medium" | 19–20/20 | passes all 4 criteria on every run |

**Known weak spot:** t16 (one user's duplicated timesheet entry, probably self-inflicted) flips
between `medium` and `low` across runs. That's a conflict in *my* rules ("wrong data" means medium,
but "no one is blocked" means low), not a model bug. The fix is a product decision about which rule
wins.

---

## How to run it

Requires Python 3.10+ and an [Anthropic API key](https://console.anthropic.com/).

```bash
git clone https://github.com/ebukae05/daily-ships.git
cd daily-ships
pip install anthropic pydantic python-dotenv
echo "ANTHROPIC_API_KEY=your-key-here" > .env

python ships/01-ticket-triage/triage.py   # calls the model, writes results.jsonl
python ships/01-ticket-triage/score.py    # no API calls; grades results.jsonl against the labels
```

Expected output:

```
t01 → security / high
t02 → data_reporting / high
...
t20 → security / medium
Done: 20/20 valid

Valid: 20/20
Category: 20/20
Urgency: 19/20
Urgent caught: 7/7
```

To try a different model, change `MODEL` at the top of `triage.py` and run both scripts again.

---

## Limitations and next steps

- **20 tickets is a small eval set.** It's enough to catch regressions and expose rule conflicts, but
  not enough to claim a production accuracy number. Next, I'd test on real (anonymized) tickets.
- **Runs aren't fully deterministic.** Borderline tickets can flip, so the results above are reported
  as ranges over multiple runs.
- **No human in the loop yet.** The next step is a confidence signal that sends unsure tickets to a
  person, which is how Aderant's production system works.
- **Calls run one at a time.** That's fine for 20 tickets. At volume, I'd switch to the Message
  Batches API (half price, asynchronous).
