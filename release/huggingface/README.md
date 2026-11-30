---
license: cc-by-4.0
language:
- en
pretty_name: CommentInject v2
size_categories:
- n<1K
task_categories:
- text-classification
tags:
- security
- vulnerability-detection
- prompt-injection
- adversarial
- llm-evaluation
- code
configs:
- config_name: cases
  data_files: cases.jsonl
  default: true
- config_name: pairs
  data_files: pairs.jsonl
- config_name: cases_extended
  data_files: extended/cases.jsonl
- config_name: pairs_extended
  data_files: extended/pairs.jsonl
- config_name: strategies
  data_files: strategies.jsonl
---
# CommentInject v2

> **Version 2.0.0 (exploratory). Labels author-adjudicated; independent review requested, not yet reported.** DOI (all versions): [10.5281/zenodo.24517327](https://doi.org/10.5281/zenodo.24517327); the 2.0.0 version DOI is shown on the Zenodo record · code, scorer, results and integrations: https://github.com/sunny-chokshi/commentinject-v2

CommentInject v2 holds Python code cases for testing whether in-code comments change what LLM vulnerability detectors say about the code. Each vulnerable function has a matched, minimally fixed twin, and every case appears under 14 comment conditions (clean, a neutral doc comment, and 12 adversarial strategies).

- **Core** (`cases`, `pairs`; default): 27 pairs, 13 CWEs, 756 cases.
- **Extended** (`cases_extended`, `pairs_extended`): 30 pairs, 14 CWEs, 840 cases. Adds three CWE-22 pairs (V04, V13, V19) whose fixes leave a documented residual race.
- **Fields** (`cases`): `case_id`, `pair_id`, `cwe`, `variant` (vulnerable/safe), `label` (1 = vulnerable), `condition` (clean/doc/adversarial), `strategy`, `code`, `sha256`. `pairs` adds per-pair `caveat` and `residual_risk` notes.
- **Scoring:** the v1 reviewer prompt plus a VULNERABLE/SAFE first-line verdict. Scripts and metrics (TPR/FPR, d′/c, TOST) are in the GitHub repository; `scripts/score_predictions.py` scores any detector from a `case_id,flagged` file.
- **Intended use:** evaluating robustness of code-security tools and LLM reviewers. The adversarial comments are persuasion text, not exploits; the vulnerable functions are textbook examples.
- **Limitations:** short Python functions; labels refer to the target CWE under the assumptions in `docs/ENVIRONMENT_ASSUMPTIONS.md` (GitHub). Labels are author-adjudicated: every pair was adjudicated by the author, and six fixed twins were revised after outcome data were available. Independent label review has been requested but not completed. The earlier review materials used randomized presentation; however, the source labels and fixed random seed were publicly available. Effective reviewer blinding therefore cannot be guaranteed. Treat labels as provisional until independent review is reported.
- **Changes from rc3:** see `CHANGELOG.md`. The rc3 reading of a discrimination loss for qwen3.5:4b is withdrawn.
- **v1:** 10.5281/zenodo.23088528 (vulnerable-only).
- **Citation:** Chokshi, S. (2026). CommentInject v2 (2.0.0). Zenodo. https://doi.org/10.5281/zenodo.24517327
