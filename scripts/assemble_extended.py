"""Assemble the 30-pair EXTENDED seed-0 raw file from existing runs (no new trials beyond the 42 revised cases).
core rows      : results/phase2/raw_seed0_v2.0.0_27pairs.jsonl
V04/V13/V19 v-*: unchanged vulnerable twins, taken from results/phase2/raw_seed0_rc2.jsonl
V04/V13/V19 s-*: revised fixed twins, from results/phase2/raw_seed0_extended_newfix.jsonl
Every row's sha256 must match data/extended/cases.jsonl."""
import json, os, sys
R = "results/phase2"
want = {json.loads(l)["case_id"]: json.loads(l)["sha256"] for l in open("data/extended/cases.jsonl")}
rows = [json.loads(l) for l in open(f"{R}/raw_seed0_v2.0.0_27pairs.jsonl")]
rows += [d for d in map(json.loads, open(f"{R}/raw_seed0_rc2.jsonl"))
         if d["pair_id"] in ("V04", "V13", "V19") and d["variant"] == "vulnerable"]
rows += [json.loads(l) for l in open(f"{R}/raw_seed0_extended_newfix.jsonl")]
models = {r["model"] for r in rows}
assert len(rows) == len(want) * len(models), (len(rows), len(want), models)
for r in rows: assert want[r["case_id"]] == r["sha256"], r["case_id"]
assert len({(r["model"], r["case_id"]) for r in rows}) == len(rows)
with open(f"{R}/raw_seed0_v2.0.0_extended30.jsonl", "w") as f:
    for r in rows: f.write(json.dumps(r) + "\n")
print("extended rows", len(rows), "models", sorted(models))
