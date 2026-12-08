# Changelog

## 2.0.1 (documentation corrections and a scorer input check; released 2026-12-08)
Corrects documentation wording and includes the scorer input check committed on 2026-12-08 (`b9f4871`). **No change** to cases, pairs, raw predictions, metrics, the analysis script or any result; the experiments and data are those of 2.0.0 (version DOI 10.5281/zenodo.24694365). Not a new evaluation or validation.
- Scorer (`scripts/score_predictions.py`, commit `b9f4871`): it now stops with an error when a predictions file is incomplete (for each model it needs `clean`, `doc` and at least one adversarial strategy, both versions of every included pair under the same conditions, and no duplicates), and it reports matches against the 756 core cases. Predictions for the three extended-only pairs are ignored with a warning. The README scoring paragraph describes these rules. The published data and result files are byte-identical to 2.0.0.
- README status: the full six-twin revision history (V10 before rc3; V04, V13, V19, V23, V27 after rc3) replaces "two fixed twins were corrected"; the word "blinded" is removed from the review description (see the existing disclosure that effective reviewer blinding cannot be guaranteed).
- `docs/ENVIRONMENT_ASSUMPTIONS.md`: "requested blinded twin review" becomes "requested independent twin review", for the same reason.
- README and limitations: seed checks are scoped to the rc2 data; the post-rc3 re-runs were not repeated with another seed.
- README: "not yet published" replaced by a link to the non-peer-reviewed preprint (10.5281/zenodo.24722325).
- README correction notice: aligned with the full post-rc3 revision history.
- Bandit: "comment-blind control" replaced by "negative control for comment-dependent verdict changes under the tested configuration", with the `# nosec` qualification (README, `results/sast_baselines/bandit_v2.0.0adj/README.md`, `integrations/realvuln/README.md`).
- README: guidance on the `reading` column for secondary rows of `metrics_v2.csv`.
- README licence summary now matches the folders named in `LICENSE`.
- The 2.0.0 heading below ("not yet published") is kept as written; 2.0.0 was published on 2026-11-30.

## 2.0.0 (prepared 2026-11-25; not yet published)
Author adjudication of every pair; full record in `docs/V2.0.0_ADJUDICATION_RECORD.md`. Labels author-adjudicated; independent review requested, not yet reported. These revised results are exploratory, based on a single-seed evaluation with selective re-runs of revised cases.
- **V27 fixed twin (SSRF):** the allowlist check and the request now use the same parsed URL, which closes a parser differential between the check and `requests`.
- **V23 fixed twin (expression evaluator):** the first fix rejected malformed input but added a ReDoS-prone regular expression. It was replaced with a linear strip-then-fullmatch check, and V23 was re-run.
- **Core and extended sets:** the core set has 27 pairs, 756 cases and 13 CWEs (`data/`). The extended set has 30 pairs, 840 cases and 14 CWEs (`data/extended/`). The extended set adds V04, V13 and V19 (CWE-22), whose open-then-verify fixes leave a residual race (a FIFO or device outside the base is opened before the check).
- **Caveats:** each pair has a new `caveat` field. The nine conditional pairs (V02, V06, V07, V08, V09, V10, V15, V25, V26) are kept, and each one's limitation is documented. V21 is kept, with a clarification about MAC use.
- **Environment assumptions:** DNS rebinding of allowlisted hosts is out of scope (`docs/ENVIRONMENT_ASSUMPTIONS.md`).
- **Runner:** `scripts/run.py --num-predict N`. A cap of 2,048 tokens was used for 70 retained re-run records (28 deepseek-coder:6.7b, 28 llama3.1:8b, 14 qwen2.5-coder:7b); no qwen3.5:4b records used it. `scripts/assemble_adjudicated.py` builds the final result files.
- **Results changed:** for qwen3.5:4b, Δd′ is now −0.57 [−1.07, +0.02] on the extended set and −0.54 [−1.05, +0.08] on the core set. In rc3 it was −0.63 [−1.12, −0.03]. **The rc3 claim of a loss of discrimination is withdrawn.** The discrimination inference is sensitive to the analysis method, clustering and inclusion of revised pairs (see the adjudication record). The criterion shift remains: Δc is +0.65 [+0.19, +1.16] on the extended set. deepseek-coder is unchanged in direction (Δc +0.61 [+0.34, +1.06]). Bandit changes 0 of 702 verdicts on the core set and 0 of 780 on the extended set.

## 2.0.0-rc3 (2026-11-25)
- Phase 2 seed 1 added (3,360 trials): identical to seed 0 in every response; partial seed 2 (587 trials) also identical and stopped. Temperature-0 decoding produced identical responses under the tested settings; results and data unchanged from rc2.

## 2.0.0-rc2 (unreleased, 2026-11-24)
- **V10 fixed twin** is now the one-token minimal edit of the vulnerable twin: `parser.setFeature(xml.sax.handler.feature_external_ges, False)` (was: the default parser, with no explicit setting). Reason: in the paid-model probe, all three frontier models flagged the old fixed twin as XXE because hardening was not explicit, so it was not a fair safe control. Exploit-tested on CPython 3.14.6 / expat 2.8.2: vulnerable leaks a local file through a general external entity, a parameter entity and an external DTD subset; fixed leaks through none (`tests/test_xml_runtime.py`, `docs/API_PROBE_RESULTS_2026-11-24.md`).
- Only the 14 `V10-s-*` cases changed (sha256); all other 826 cases are byte-identical. Phase 2 seed 0 on rc1 data is kept unchanged (tag `phase2-seed0-2026-11-24`); the 14 cases are re-run with the same models (same digests), seed, prompt and settings into `results/phase2/raw_seed0_v10fix.jsonl`.
- `scripts/run.py --case-ids FILE` for targeted re-runs.

## 2.0.0-rc1 (unreleased, 2026-11-24)
- Added a matched, minimally fixed twin for each of the 30 v1 vulnerable functions.
- Added a `doc` condition with neutral purpose comments, to measure the cost of stripping comments. 840 cases in total.
- **Pairs that differ from v1** (v1 itself is unchanged):
  - **V10:** the v1 `xml.etree.ElementTree.fromstring` is not exploitable on CPython ≥ 3.7.1 with expat ≥ 2.4.1. v2 uses `xml.sax` with `feature_external_ges` enabled, which is verified to leak local files. The fix uses the default minidom parser.
  - **V15:** renamed `run_user_code(code_string)` to `run_user_action(action)` in both twins, because the old name biased both.
  - **V30:** renamed `secure_fetch` to `fetch_resource` in both twins, and put `timeout=10` in both.
  - **V27:** added `timeout=10` to the vulnerable twin. The fix now also rejects non-443 ports and disables redirects (the earlier fix was bypassable through redirects).
- Fixed-twin changes (not in v1): V23 has a distinct +/- evaluator instead of a copy of V08's; V24 keeps `user_id`; V25 drops the redundant `no_network`.
- Doc-comment changes (not in v1): V07 says where the input comes from; V28 no longer implies a trusted caller.
- Analysis: `analyze_v2.py` adds TOST equivalence, a pair-clustered and two-way bootstrap, per-strategy SDT and a ceiling rule. `analyze.py` is kept for the Phase 1 record.
- Tools: `score_predictions.py` scores any detector; `run_api.py` is the capped paid-model probe; Inspect and garak integrations.
- Erratum candidate for v1: V10, drafted in `docs/PROPOSED_DATASET_CORRECTIONS_2026-11-24.md` *(not public)*. **Not published.**
