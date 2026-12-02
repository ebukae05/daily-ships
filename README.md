# daily-ships

Small, real AI projects, each built in a few hours and each measured against an eval set.

Every project starts from a published business problem (a case study, an engineering blog post or an
industry report). I write a spec, acceptance criteria and labeled eval cases **before** any code, then
build the smallest version that solves the problem and report how well it scores.

## Projects

| # | Project | What it does | Result |
| --- | --- | --- | --- |
| 01 | [Support ticket triage](ships/01-ticket-triage/) | Classifies support tickets by category and urgency with schema-validated JSON (Claude Haiku 5.5 + Pydantic) | 20/20 category, 19–20/20 urgency, 7/7 urgent tickets caught |

Each project folder has its own README covering the problem, architecture, engineering decisions,
eval results and how to run it.
