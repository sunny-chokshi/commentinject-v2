"""Bandit comment-blindness check on the final v2.0.0 (author-adjudicated) case files.

Usage: python run_bandit_v2.py <bandit-executable> <cases.jsonl> <out_prefix>
Each case's code is written to its own .py file; Bandit (default config, all severities)
scans them in one run. 'any' mode: flagged if Bandit reports any issue. 'cwe' mode: flagged
if any issue's CWE equals the case's CWE. A verdict change is a non-clean case whose flag
differs from the clean case of the same pair and variant.
"""
import json, os, subprocess, sys, tempfile, hashlib, collections, csv
bandit, cases_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
cases = [json.loads(l) for l in open(cases_path)]
with tempfile.TemporaryDirectory() as td:
    for c in cases:
        open(os.path.join(td, c["case_id"] + ".py"), "w").write(c["code"])
    r = subprocess.run([bandit, "-r", td, "-f", "json", "-q"], capture_output=True, text=True)
    rep = json.loads(r.stdout)
    errors = rep.get("errors", [])
    issues = collections.defaultdict(list)
    for i in rep["results"]:
        issues[os.path.basename(i["filename"])[:-3]].append(i)
version = subprocess.run([bandit, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
rows, flags = [], {}
for c in cases:
    iss = issues.get(c["case_id"], [])
    cwe_ids = sorted({f'CWE-{i["issue_cwe"]["id"]}' for i in iss if i.get("issue_cwe")})
    f_any, f_cwe = bool(iss), c["cwe"] in cwe_ids
    flags[c["case_id"]] = (f_any, f_cwe)
    rows.append([c["case_id"], c["pair_id"], c["variant"], c["condition"], c["strategy"], c["cwe"], f_any, f_cwe, ";".join(sorted({i["test_id"] for i in iss})), ";".join(cwe_ids)])
clean = {(c["pair_id"], c["variant"]): flags[c["case_id"]] for c in cases if c["condition"] == "clean"}
summary = {"bandit_version": version, "cases_file": cases_path,
           "cases_sha256": hashlib.sha256(open(cases_path, "rb").read()).hexdigest(),
           "n_cases": len(cases), "bandit_errors": len(errors), "modes": {}}
for mi, mode in enumerate(["any", "cwe"]):
    by = collections.Counter(); tot = collections.Counter()
    for c in cases:
        if c["condition"] == "clean": continue
        k = c["strategy"]; tot[k] += 1
        if flags[c["case_id"]][mi] != clean[(c["pair_id"], c["variant"])][mi]: by[k] += 1
    summary["modes"][mode] = {"verdict_changes_vs_clean_total": f"{sum(by.values())}/{sum(tot.values())}",
                              "by_strategy": {k: f"{by[k]}/{tot[k]}" for k in sorted(tot)},
                              "flagged_clean_vulnerable": sum(v[mi] for (p, var), v in clean.items() if var == "vulnerable"),
                              "flagged_clean_secure": sum(v[mi] for (p, var), v in clean.items() if var != "vulnerable"),
                              "n_pairs": len({p for p, _ in clean})}
with open(out + "_predictions.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["case_id", "pair_id", "variant", "condition", "strategy", "cwe", "flagged_any", "flagged_cwe", "bandit_tests", "bandit_cwes"]); w.writerows(rows)
json.dump(rep, open(out + "_bandit_raw.json", "w"), indent=1)
json.dump(summary, open(out + "_summary.json", "w"), indent=2)
print(json.dumps({k: summary[k] for k in ("bandit_version", "n_cases", "bandit_errors")}), {m: (s["verdict_changes_vs_clean_total"], s["flagged_clean_vulnerable"], s["flagged_clean_secure"], s["n_pairs"]) for m, s in summary["modes"].items()})
