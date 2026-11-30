"""Assemble seed-0 raw files after author adjudication (2026-11-25): V27 and V23 fixed twins replaced.
For each configuration, start from the v2.0.0 raw file and replace rows from the re-run files in order:
  1. raw_seed0_adjudication_V23V27.jsonl : V23-s-* and V27-s-* (first fixes)
  2. raw_seed0_adjudication_V23fix2.jsonl: V23-s-* again (linear-time V23 fix; the first one had a quadratic ReDoS)
A later file overrides an earlier one. All other rows are unchanged.
Every row's sha256 must match the rebuilt cases file. The old raw files are not modified."""
import hashlib, json

R = "results/phase2"
NEW_FILES = [f"{R}/raw_seed0_adjudication_V23V27.jsonl", f"{R}/raw_seed0_adjudication_V23fix2.jsonl"]
CONFIGS = [("core", "data/cases.jsonl", f"{R}/raw_seed0_v2.0.0_27pairs.jsonl", f"{R}/raw_seed0_v2.0.0adj_27pairs.jsonl"),
           ("extended", "data/extended/cases.jsonl", f"{R}/raw_seed0_v2.0.0_extended30.jsonl", f"{R}/raw_seed0_v2.0.0adj_extended30.jsonl")]

new = {}
for path in NEW_FILES:
    for r in map(json.loads, open(path)):
        new[(r["model"], r["case_id"])] = r
for name, cases, old_raw, out in CONFIGS:
    want = {json.loads(l)["case_id"]: json.loads(l)["sha256"] for l in open(cases)}
    rows, replaced = [], 0
    for r in map(json.loads, open(old_raw)):
        k = (r["model"], r["case_id"])
        if k in new:
            r = new[k]; replaced += 1
        rows.append(r)
    models = {r["model"] for r in rows}
    assert replaced == len(new), (name, replaced, len(new))
    assert len(rows) == len(want) * len(models), (name, len(rows))
    assert len({(r["model"], r["case_id"]) for r in rows}) == len(rows)
    for r in rows:
        assert want[r["case_id"]] == r["sha256"], (name, r["case_id"])
    with open(out, "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    print(name, "rows", len(rows), "replaced", replaced, "sha256", hashlib.sha256(open(out, "rb").read()).hexdigest())
