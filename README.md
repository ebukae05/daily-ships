# daily-ships

One small, real, evaluated AI ship per day.

```
daily-ships/
├── .claude/agents/ship-reviewer.md   reviews each day's ship
├── SHIP_TEMPLATE.md                  copy into each new ship folder as SHIP.md
├── common/                           shared helpers you build once and reuse
│   ├── llm.py                        one place that calls the model (timeouts, retries, cost logging)
│   └── evals.py                      load cases, run, score, print a table
├── ships/
│   ├── 01-ticket-triage/
│   │   ├── SHIP.md
│   │   ├── REVIEW.md                 written by ship-reviewer
│   │   ├── evals/cases.jsonl
│   │   └── ...code
│   └── 02-.../
└── SCORES.md                         one line per day: date, ship, total /30, biggest gap
```

## Every day
1. `mkdir ships/NN-name && cp SHIP_TEMPLATE.md ships/NN-name/SHIP.md`
2. Find a real business source for today's problem and fill in section 0. Then fill in section 1
   **with no AI** (15 min). Commit it: `git commit -m "ship NN: brief"`
   Where to look: company engineering blogs (Stripe, Uber, Airbnb, DoorDash, Shopify),
   10-K risk factors and earnings call transcripts, McKinsey / Deloitte / Gartner reports,
   HBR case studies, published customer case studies from AI vendors.
3. Build. Eval. Fill in the rest of SHIP.md. Commit.
4. In Claude Code: `Use the ship-reviewer agent on ships/NN-name/`
5. Add a line to SCORES.md: date, ship, total, biggest gap.

## Rules
- Every ship starts from a real business problem with a cited source. The source is your portfolio pitch:
  "Company X reported problem Y costs Z. I built this, and it scores N on my eval."
- Section 1 is committed before any code, so the review can check it.
- Max 3 hours per ship. If it's not done, ship the smaller version.
- At least 10 eval cases. Change one thing at a time.
- API keys in `.env` only (gitignored).
