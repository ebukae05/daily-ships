# Ship 01: Support ticket triage

Date: 2026-12-02
Time spent: __ hrs

## 0. Source (the real problem)
**Business source:** Case study, Aderant (AWS customer story)
https://www.zenml.io/llmops-database/governed-ai-ticket-triage-and-operational-knowledge-enrichment
**The problem it states (one line, their words):** "Engineer teams spent too much time trying to understand and process tickets, understand client environments, find relevant runbooks and queue tickets"
**Numbers it gives (cost, volume, % failing):**
15-25 minutes per ticket trying to understand the ticket, client environment,picking the team, searching old environments and queueing the ticket

268 clients to keep track of
38-person team
**What they tried, if mentioned:**
not mentioned

## 1. Write BEFORE any code or AI (15 min)

**Customer:** who exactly (support operations lead, Sierra Ops)
**Pain, in their words:** "engineers going through tickets by hand, 15-25 minutes per ticket"
**How often / what it costs:** e.g. "15-25 minutes per ticket which causes 8-14 hours of engineering time per week"
**Data path:** support tickets -> my triage script -> JSON{category, urgency, reason} -> routed to the team's queue
**Decision point:** the tool supports or replaces the human triage process
**First release (in):**
- 20 given tickets will get classified into a category and an urgency with reason and return valid json
**Not in this release (out):**
- route tickets to the team's queue
- go into legacy environments
**Acceptance criteria (how I'll know it works):**
- Format: 100% of outputs are valid JSON matching the schema (enums only)
- Category accuracy: ≥ 90% (18/20). A misroute causes a delay, not an outage; no human review step yet, so the model must carry it alone.
- Urgency accuracy overall: ≥ 95% (19/20)
- Urgent tickets caught: 100% (0 false negatives)
**My approach (no AI, my own idea):**
- Input: one support ticket (text). Output: JSON {"ticket_id", "reason", "category", "urgency"}.
  Reason comes first so the model explains before it labels.
- - Categories (defined in the prompt, enforced as enums):
  - security: unauthorized access, data exposure, suspicious activity, vulnerability reports
  - data_reporting: data in the product is wrong, missing, or duplicated (reports, dashboards, exports, imports)
  - how_to: questions about using or configuring the product; nothing is broken
  - bug_outage: the software itself misbehaves: errors, crashes, login failures, pages down, slow
  Boundary rules:
  - Data values correct but displayed wrong → bug_outage
  - Requests for security documents (SOC 2, encryption info) → how_to (nothing is wrong)
- Urgency (by impact, not by category):
  - high: a client is down or many users are blocked; active breach; data loss. Act now.
  - medium: one feature or user blocked with a workaround; vulnerability report; wrong data. Fix same day.
  - low: questions, cosmetic issues, requests. No one is blocked.
- Format: use the provider's native structured outputs (constrained decoding) +
  a Pydantic model to validate. Check stop_reason; set max_tokens with room.
- Correctness: 20 hand-labeled tickets in evals/cases.jsonl (incl. 5 tricky ones).
  score.py compares model output to my labels: valid-JSON rate, category accuracy,
  urgency accuracy, urgent recall. Prints every miss.
- When it's wrong or unsure: today, log and read every miss to find patterns.
  Later: confidence threshold that sends unsure tickets to a human (like Aderant).

## 2. AI help for coming up with the idea
Circle one. This is about the idea, not the code.
- 0: my idea, no AI help
- 1: AI gave hints, I chose the approach
- 2: discussed options with AI, then I chose
- 3: AI proposed the approach

Notes on what I asked AI and why:

## 3. Eval
**Eval set:** 20 cases (handwritten)
**Metric:** valid-JSON rate, category accuracy, urgency accuracy, urgent recall
**Baseline score:** 
Valid 20/20, Category 20/20, Urgency 17/20, Urgent caught 7/7.
After fixing 2 labels that contradicted my own definitions (t16, t20): Urgency 19/20
(only miss: t18).
**Changes (one at a time):**
| Added "how_to = low unless team blocked; deadline doesn't raise urgency" | 19/20 → 19/20 (t18 fixed, t20 broke; confirmed over 2 runs) | Revise |
**Final score:** 
Valid 20/20, Category 20/20, Urgency 19 to 20/20 depending on the
run (t16 flips), Urgent caught 7/7. All 4 acceptance criteria pass on every run.

**findings:**
  t16 flips between medium and low across runs. My definitions conflict
  ("wrong data" = medium vs "no one blocked" = low). Next time: decide which rule wins.
## 4. Ship
**How to run it:**
pip install anthropic pydantic python-dotenv
add ANTHROPIC_API_KEY to .env
python ships/01-ticket-triage/triage.py
python ships/01-ticket-triage/score.py
**Demo / link:**https://github.com/ebukae05/daily-ships
**What broke and how I fixed it:**
invalid API key, i had to delete the key out of the systems env variables

## 5. Plain-language summary for a manager (5 sentences max)
Engineers spend about 15 to 25 minutes per ticket figuring out what it is and who should handle it, which costs about 9 to 17 engineering hours a week. I built an AI tool that assigns each ticket to a team and an urgency level, with a short reason. On 20 test tickets, it sorted all of them to the right team, flagged every urgent ticket, and got the urgency level right on 19 to 20, depending on the run. The trade-off: one borderline ticket flips between medium and low because two of our urgency rules conflict, so we need to decide which rule wins. Next, I'd test it on real tickets and add a confidence threshold so unsure tickets go to a human.

## 6. Tomorrow I'll do better at:
Start the ship at 9:00 before anything else, and set a 2.5-hour timer. If a setup problem takes more than 20 minutes, ask for help instead of grinding.
