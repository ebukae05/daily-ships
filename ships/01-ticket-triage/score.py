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

valid = 0
category_correct = 0
urgency_correct = 0
urgent_total = 0
urgent_caught = 0

for tid, label in labels.items():
    r = results[tid]

    if "error" in r:
        print(f"ERROR {tid}: {r['error']}")
        continue
    valid += 1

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

print(f"Valid: {valid}/20")
print(f"Category: {category_correct}/20")
print(f"Urgency: {urgency_correct}/20")
print(f"Urgent caught: {urgent_caught}/{urgent_total}")

print()
print("Format:", "PASS" if valid == 20 else "FAIL")                            
print("Category:", "PASS" if category_correct >= 18 else "FAIL")               
print("Urgency:", "PASS" if urgency_correct >= 19 else "FAIL")                 
print("Urgent caught:", "PASS" if urgent_caught == urgent_total else "FAIL")  
