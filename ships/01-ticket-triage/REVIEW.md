# Review: Ship 01, Support ticket triage

Reviewed: 2026-12-02. I read SHIP.md, README.md, triage.py, score.py, evals/cases.jsonl, results.jsonl and the git history. I ran `score.py` on the committed results, then ran `triage.py` + `score.py` twice from a fresh `git clone` (copying the existing `.env`).

## Scores

| # | Category | Score |
| --- | --- | --- |
| 1 | Problem understanding | 3 / 5 |
| 2 | Requirements and scope | 4 / 5 |
| 3 | Idea independence | 2 / 5 |
| 4 | Evaluation | 3 / 5 |
| 5 | Shipping | 4 / 5 |
| 6 | Communication | 4 / 5 |
| | **Total** | **20 / 30** |

## Git timeline (ships/01-ticket-triage)

```
4b5981a 02:25  "#01: breach"              SHIP.md sections 0-1 (+ root test_call.py smoke test)
efb9d14 02:42  brief + first 12 eval cases (fills the [FILL IN] categories/urgency in "My approach")
fc1d71c 03:05  20 eval cases
1cb3dd3 03:44  triage.py, baseline run      <- first ship code
74155ab 15:06  "fix t16, t20 urgency labels: match my judgement"   <- labels edited after seeing model output
8e29c3e 15:30  score.py
a550f2e 15:32  score.py pass/fail lines
02a54e2 16:05  "complete": prompt v2+v3 in one diff, SHIP.md sections 3-6
2e9d123 16:10  ship README
```

Section 1 (problem, requirements, approach) was committed at 02:25, about 80 minutes before the first ship code at 03:44. That is good. Two things undercut it. The eval labels were changed after the baseline run. And `score.py`, the thing that defines "pass", was written after the model had already been run.

---

## 1. Problem understanding: 3/5

**Evidence**
- The source is cited with a link and a quote in the source's words (SHIP.md:7-9): Aderant case study, "Engineer teams spent too much time trying to understand and process tickets, understand client environments, find relevant runbooks and queue tickets." The numbers are carried over: 15-25 min/ticket, 268 clients, 38-person team (SHIP.md:11-14).
- The customer is "support operations lead, Sierra Ops" (SHIP.md:20). "Sierra Ops" doesn't appear in the source and is never explained. The template text "who exactly" was left in place.
- The cost line still begins with the template's "e.g." (SHIP.md:22): "15-25 minutes per ticket which causes 8-14 hours of engineering time per week". No ticket volume is given, so 8-14 hrs/week can't be derived. The manager summary then says "9 to 17 engineering hours a week" (SHIP.md:94). Two different numbers, neither sourced.
- **Build vs. source problem:** The source's 15-25 minutes covers understanding the ticket, understanding the client environment, finding runbooks and queueing. This ship covers only the first part, reading the text and assigning a category and urgency. That is the easiest slice. The harder, higher-value parts (environment context, runbook lookup) are pushed to "out" (SHIP.md:28-29). Scoping it that way is fine, but nothing says how many of the 15-25 minutes the build actually saves. If classification takes 1 minute of the 20, the ROI framing in the summary is wrong.

**Fix:** Name the real customer (Aderant's support ops lead, or a clearly labeled stand-in). Put a ticket volume next to the cost so the hours/week comes from arithmetic. Estimate what share of the 15-25 minutes is classification, as opposed to environment and runbook lookup.

## 2. Requirements and scope: 4/5

**Evidence**
- The acceptance criteria are testable and were committed before code (4b5981a, SHIP.md:30-34): 100% valid JSON, category ≥ 18/20, urgency ≥ 19/20, urgent recall 100%. The trade-off reasoning is written down: "A misroute causes a delay, not an outage."
- An explicit "out" list exists (SHIP.md:27-29), but it is thin: two bullets. It doesn't mention the human-in-the-loop or confidence routing. The README adds that item later (README.md:32).
- "Decision point: the tool supports or replaces the human triage process" (SHIP.md:24) is undecided. It matters, because the 100% urgent-recall bar is justified by "no human review step yet". Supporting and replacing a human have different bars.
- The criteria stayed fixed, but the labels they're measured against did not (see #4).

**Fix:** Commit to one decision point ("supports: a human confirms every high"). Also add what happens to the 1 in 20 the model gets wrong to the in/out list.

## 3. Idea independence: 2/5

**Evidence**
- Section 2 is blank. No level is circled and "Notes on what I asked AI and why:" is empty (SHIP.md:58-65). **There is no self-reported level, so it can't be checked against the evidence.**
- The first commit (4b5981a) holds a fully written "My approach" with structured placeholders that aren't in SHIP_TEMPLATE.md (whose approach section is a single `-`), for example `Categories: [FILL IN: your 4 categories + one line on what each means]. Urgency: [FILL IN: e.g. low / medium / high]`. It also has polished design choices ("Reason comes first so the model explains before it labels", "native structured outputs (constrained decoding)", "Check stop_reason", "confidence threshold ... (like Aderant)"). A fill-in-the-blank skeleton with prescribed techniques looks like an approach handed over by an AI or a scaffold, with the engineer filling in the category definitions 17 minutes later (efb9d14).
- The README "Engineering decisions" section (README.md:85-125, added in 2e9d123 five minutes after "complete") reads as generated prose. That's acceptable for docs, but it is another unreported AI touchpoint.

I scored this at level 3 ("AI proposed the approach") because the evidence points there and nothing was reported. If the skeleton really was your own, say so in section 2 and this becomes a 4-5.

**Fix:** Before starting tomorrow, circle the level and write two lines on exactly what you asked the AI. An unreported level is scored as the worst case the evidence supports.

## 4. Evaluation: 3/5

**Evidence**
- What's good: 20 cases (≥10), a stated source ("handwritten", SHIP.md:68), clear metrics (SHIP.md:69), a recorded baseline ("Urgency 17/20", SHIP.md:71), balanced classes (6/5/5/4 category, 7/7/6 urgency, which I verified), and deliberately tricky cases (t03, t18, t19, t20). `score.py` prints every miss with the model's reason (score.py:33,38), which is good practice.
- **Labels edited after seeing model output.** Commit 74155ab, "fix t16, t20 urgency labels: match my judgement", flipped t16 low→medium and t20 low→medium after the baseline. That lifted urgency from 17 to 19 without touching the system. The justification ("contradicted my own definitions") is plausible. But the README then claims "the thresholds can't drift to fit whatever the model produces" (README.md:90). Thresholds didn't drift. Labels did, and that has the same effect.
- **Prompt tuned on the test set.** Prompt v2/v3 adds rules aimed at specific cases: "for how_to tickets, a deadline alone does not raise urgency" targets t18, and "an unrecognized sign-in is at least medium" targets t20 (triage.py:35-37). There is no held-out set, so 20/20 measures how well the prompt was fitted, not how well it generalizes.
- **The change log is not one-variable-at-a-time in the record.** SHIP.md:74-75 has a table with no header and only one row (v2). The v3 change that is actually shipped is not logged in SHIP.md (it appears only in README.md:145). v2 and v3 landed in a single commit (02a54e2), and baseline results.jsonl was overwritten, so neither step's output is preserved.
- "Confirmed over 2 runs" (SHIP.md:75) and "All 4 acceptance criteria pass on every run" (SHIP.md:78) are unsupported. Only one results file exists and run counts aren't recorded. My own runs: committed results 19/20 (t16 miss); two fresh runs 20/20 and 20/20. That's consistent with the claim, but you need to record it.
- The eval cases are synthetic tickets written by the same person who wrote the rules and the labels. Real tickets are longer, multi-issue and messier.

**Fix:** Freeze labels in a commit before the first model run. Split off 5-10 held-out tickets (ideally real or anonymized public ones) that you never tune on. Save each run as `results/<step>-run<N>.jsonl` and log each change as its own row with the per-run scores.

## 5. Shipping: 4/5

**Evidence**
- It ran first try from a fresh clone. `triage.py` gave 20/20 valid, and `score.py` showed all 4 criteria PASS on both runs. `.env` is gitignored (.gitignore) and no secrets are in the history. Errors are handled per ticket without stopping the run (triage.py:72-79), and `stop_reason` and `parsed_output` are checked (triage.py:55-58).
- There are no tests. "Tests pass" here means only the eval script. No pytest and no schema/unit test for score.py.
- No `requirements.txt` or `.env.example`, and no pinned versions. Install is a bare `pip install anthropic pydantic python-dotenv` (SHIP.md:85). The code depends on a recent SDK (`messages.parse`, `output_format`, `output_config`), so an older install breaks it.
- score.py is fragile:
  - score.py:45-54 hardcode `20`, so adding a case silently breaks every percentage and pass/fail line.
  - score.py:23 `results[tid]` raises KeyError if triage.py crashed partway and a ticket is missing.
  - score.py:7,12 `open()` without `encoding="utf-8"`, while triage.py:80 writes `ensure_ascii=False`. On Windows (cp1252) the first non-ASCII model reason will crash the scorer.
- Stray root `test_call.py` (committed in 4b5981a) uses a different model (`claude-haiku-4-5`) and isn't documented.
- SHIP.md "Time spent: __ hrs" (SHIP.md:4) was never filled in.

**Fix:** Add `requirements.txt` with pinned versions and `.env.example`. Have score.py use `len(labels)`, `results.get(tid)` and `encoding="utf-8"`. Add one pytest that runs score.py on a fixture results file.

## 6. Communication: 4/5

**Evidence**
- The summary (SHIP.md:94) is 5 sentences, plain language, and covers the number ("sorted all of them to the right team, flagged every urgent ticket, ... 19 to 20"), a trade-off ("one borderline ticket flips ... we need to decide which rule wins") and a next step. A VP could act on the rule-conflict decision.
- It overstates in two places. "Assigns each ticket to a team" is wrong, since routing is explicitly out of scope (SHIP.md:28) and the categories aren't teams. And "9 to 17 engineering hours a week" contradicts section 1's 8-14 and has no stated basis.
- It doesn't say the 20 tickets were self-written, which is the single most important caveat for a manager deciding whether to trust the number.

**Fix:** Replace "to a team" with "into one of four categories". Use one sourced hours figure. Add "on 20 tickets I wrote myself" to the results sentence.

---

**Biggest gap today:** The labels and the prompt were both tuned against the same 20 self-written tickets, so "20/20, 7/7" tells you how well the prompt fits your eval set, not how it will perform on real Aderant-style tickets.

**One thing to do differently tomorrow:** Commit the frozen eval labels plus a held-out set before the first model call, and never edit either after seeing output without logging it as its own row in the change table.

**Production question:** "On a sample of our real historical tickets, which are long, multi-issue and full of client-environment detail, what is urgent recall, and when the model is wrong or unsure, how does that ticket reach a human before a client stays down?"
