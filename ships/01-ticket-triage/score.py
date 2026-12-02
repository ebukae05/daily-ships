import json
from pathlib import Path

HERE = Path(__file__).parent

labels = {}
for line in open(HERE / "evals" / "cases.jsonl"):
    case = json.loads(line)
    labels[case["ticket_id"]] = case

results = {}
for line in open(HERE / "results.jsonl"):
    r = json.loads(line)
    results[r["ticket_id"]] = r

category_correct = 0
urgency_correct = 0
urgent_total = 0
urgent_caught = 0

for tid, label in labels.items():
    r = results[tid]
    if r["category"] == label["category"]:
        category_correct += 1
    else:
        print(f"CATEGORY MISS {tid}: expected {label['category']}, got {r['category']} | {r['reason']}")

    if r["urgency"] == label["urgency"]:
        urgency_correct += 1
    else:
        print(f"URGENCY MISS {tid}: expected {label['urgency']}, got {r['urgency']} | {r['reason']}")

    if label["urgency"] == "high":
        urgent_total += 1
        if r["urgency"] == "high":
            urgent_caught += 1
print(f"Category: {category_correct}/20")
print(f"Urgency: {urgency_correct}/20")
print(f"Urgent caught: {urgent_caught}/{urgent_total}")
