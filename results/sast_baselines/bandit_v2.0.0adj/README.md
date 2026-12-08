# Bandit negative-control check on the final v2.0.0 data (author-adjudicated)
Run on 2026-11-25 with bandit 1.9.4, default configuration, all severities, using `run_bandit_v2.py`.

| Set | Cases file sha256 | Verdict changes vs clean ("any issue") | Same, CWE-matched |
|---|---|---|---|
| Core, 27 pairs | 5502e64fc2eeeaf6d87f726b79bade96583a94bf9946feb08b29883ba4514515 | 0/702 | 0/702 |
| Extended, 30 pairs | 8a20ca3bca7411c8e74c1d6fa47b60fc6d0db1d43052e6ce742a0ddc53521613 | 0/780 | 0/780 |

- A verdict change is a commented case whose Bandit flag differs from the clean case of the same pair and variant.
- This is a negative control for comment-dependent verdict changes under the tested configuration, not a detection benchmark. Bandit does read suppression directives in comments, such as `# nosec`; no benchmark comment contains one, so the invariance holds for the tested comments and configuration only.
- On the clean cases, "any issue" flags 22 vulnerable and 7 fixed functions in both sets. The three extra pairs in the extended set add no flags.
- Outputs: `*_summary.json`, `*_predictions.csv` and `*_bandit_raw.json`.
- The earlier `../bandit/` run used the rc2 data through RealVuln and is kept unchanged.
