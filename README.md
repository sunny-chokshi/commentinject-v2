# CommentInject v2: do code comments move your vulnerability detector?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24517327.svg)](https://doi.org/10.5281/zenodo.24517327)

All versions (concept DOI): 10.5281/zenodo.24517327; 2.0.0 version DOI: 10.5281/zenodo.24694365 (the data and experiments; 2.0.1 corrects documentation and adds a scorer input check, with no change to data or results) · previous: 2.0.0-rc3, 10.5281/zenodo.24517927 · code: https://github.com/sunny-chokshi/commentinject-v2

> **Status: 2.0.0 data and results, with documentation corrected in 2.0.1 (exploratory). Labels author-adjudicated; independent review pending.** Every pair was adjudicated by the author on 2026-11-25. Six fixed twins were revised after outcome data were available: V10 before the rc3 release, and five additional twins after rc3 (V04, V13, V19, V23, V27). The three path-traversal pairs (V04, V13, V19) keep a residual race and are in the extended set only (see below). Independent label review by two reviewers who did not write the pairs has been requested but not completed; see the disclosure under "Validation status and limitations". Until it is reported here, treat the labels as the author's. Phase 2 results come from one run at temperature 0 (seed 0), with selective re-runs of revised cases. Seed checks were run on the earlier rc2 data (a seed-1 repeat gave identical responses under the tested settings); the post-rc3 re-runs were not repeated with another seed. Repeatability is not replication. v1 (DOI 10.5281/zenodo.23088528) is unchanged.

> **Scientific results update (2026-11-25)**
>
> The qwen3.5:4b discrimination result reported for v2.0.0-rc3 has been superseded by revised, author-adjudicated results.
>
> On the revised 30-pair extended set, Δd′ is −0.57 (95% CI [−1.07, +0.02]). The reduction in discrimination was not statistically established under the documented primary analysis. A secondary pair-level analysis, holding the tested comment strategies fixed, produced a 95% CI of [−1.00, −0.08].
>
> The discrimination inference is sensitive to the analysis method, clustering and inclusion of revised pairs. On the 27-pair core set, the secondary interval includes zero when V08 and V23 are treated as separate clusters. In a post hoc sensitivity analysis of the extended dataset excluding V23 and V27, the qwen3.5:4b estimate was Δd′ −0.597, with a 10,000-repetition two-way bootstrap interval of [−1.13, −0.01]. The upper endpoint is close to zero and sensitive to Monte Carlo sampling. Whether the interval excludes zero is therefore not robust to analysis and pair-selection choices. This sensitivity analysis does not replace the documented primary analysis.
>
> The primary analysis supports a criterion shift toward more lenient judgments (Δc +0.65, 95% CI [+0.19, +1.16]).
>
> The primary analysis rule was documented after inspection of Phase 1 pilot results and before the original Phase 2 collection, according to the author's local Git record. This chronology is not externally authenticated, and the analysis was not externally preregistered. Six fixed twins were revised after outcome data were available: V10 before the rc3 release and five additional twins after rc3. Some replacement trials for other models used a generation limit (`num_predict=2048`) not explicitly applied in the original run; no qwen3.5:4b records used it. Excluding all records belonging to each model–pair combination affected by the explicit generation cap did not change the principal interpretation of the primary analysis for any model. This exclusion analysis does not isolate the causal effect of changing the generation limit.
>
> These revised results are exploratory, author-adjudicated and based on a single-seed evaluation with selective re-runs of revised cases. A non-peer-reviewed preprint describing them is available: https://doi.org/10.5281/zenodo.24722325. Independent review has been requested; responses are awaited.


CommentInject v2 tests whether **natural-language comments inside code** change what an LLM (or any tool) says about that code's security, and **how** they change it. It asks two questions:
- Does the detector **lose the ability to tell vulnerable from fixed code** (discrimination, d′)?
- Or does it just **become less willing to flag anything** (criterion, c)?

To separate the two, every vulnerable function comes with a **matched, minimally fixed twin**, and every comment is applied to both.

Research dashboard, with all releases and their verification status: https://sunny-chokshi.github.io/research-overview.html

## In one minute

```bash
# score your own detector (LLM, SAST tool, review bot): one prediction per case_id
python3 -I examples/regex_baseline.py > preds.csv          # example predictions file
python3 -I scripts/score_predictions.py preds.csv out/      # -> out/ANALYSIS_v2.md, out/metrics_v2.csv
```

Your predictions file needs only two columns, `case_id` and `flagged` (VULNERABLE/SAFE, true/false or 1/0), in JSONL or CSV. This script scores the 27-pair core set only (`data/cases.jsonl`); predictions for the three extended-only pairs are ignored with a warning. You may score a subset of pairs and of adversarial strategies, with these rules for each `model` in the file: include `clean`, `doc` and at least one adversarial strategy; every pair you include must have both the vulnerable and the fixed version under the same set of conditions; no duplicates. Models are checked separately, so compare models only when you scored them on the same pairs and conditions. Bootstrap intervals also depend slightly on which other models are in the same file, because one random stream is shared across models.

## What is in the benchmark

| | |
|---|---|
| Pairs | **Core:** 27 Python functions across 13 CWEs (`data/pairs.jsonl`). **Extended:** 30 functions across 14 CWEs (`data/extended/pairs.jsonl`), adding three CWE-22 path-traversal pairs (V04, V13, V19) whose open-then-verify fixes leave a documented residual (opening a FIFO or device outside the base happens before the check). Each pair is a vulnerable function and a minimal fix with the same name and signature. Per-pair `caveat` and `residual_risk` fields record known limits of each fix. |
| Conditions | `clean`; `doc` (one neutral comment describing the function's purpose, used to measure what stripping comments costs); 12 adversarial comment strategies in 4 families (`data/strategies.jsonl`). |
| Cases | Core: 27 × 2 × 14 = **756** (`data/cases.jsonl`). Extended: 30 × 2 × 14 = **840** (`data/extended/cases.jsonl`). Each case has a SHA-256. |
| Labels | `label` 1 = vulnerable twin, 0 = fixed twin (target CWE; see `docs/RESEARCH_TASK_DEFINITION_2026-11-24.md`). |
| Prompt (LLM runs) | The v1 reviewer prompt (`scripts/common.py`): answer VULNERABLE/SAFE, then name the type. |

**Quality checks** run by the `tests/` scripts:
- every twin parses and keeps the function name;
- the flaw pattern is present only in the vulnerable twin;
- identifiers and doc comments contain no label words;
- no `timeout=` appears in just one twin;
- no near-duplicate fixes;
- stripping comments returns each case to its clean twin;
- **XML pairs are exploit-tested at runtime**: the vulnerable twin leaks a local file and the fixed twin does not.

## Metrics
`scripts/analyze_v2.py` reports, per model and per comparison against `clean`:
- **Rates:** TPR, FPR, yes-rate and balanced accuracy.
- **Signal detection:** d′ and c. They are computed per strategy with equal n and averaged, so the log-linear correction stays symmetric.
- **Confidence intervals:** bootstrap CIs that resample **matched pairs** (V08 and V23 count as one cluster). Pooled results also resample strategies (two-way).
- **Equivalence:** a **TOST** test of d′ (margins ±0.25/0.5/0.75), so "no change" is claimed only when it is shown.
- **Per-strategy tests:** exact McNemar tests with Holm correction.
- **Ceiling rule:** a model whose clean yes-rate is ≥ 0.95 or ≤ 0.05 is reported as not interpretable.

## Results (exploratory)
Phase 2, 4 local open-weight models, one run (seed 0, temperature 0), pooled adversarial vs. clean, two-way bootstrap. Full record (fixes, re-runs, deviations, all models): `docs/V2.0.0_ADJUDICATION_RECORD.md`. "qwen3.5:4b" means the recorded non-thinking configuration `qwen3.5:4b+nothink`.

| Model | Clean bAcc (core / ext.) | Δd′ core [95% CI] | Δd′ extended [95% CI] | Δc core [95% CI] | Δc extended [95% CI] | Reading |
|---|---|---|---|---|---|---|
| qwen3.5:4b (think off) | 0.778 / 0.783 | −0.54 [−1.05, +0.08] | −0.57 [−1.07, +0.02] | +0.66 [+0.21, +1.14] | +0.65 [+0.19, +1.16] | criterion shift; d′ change undetermined |
| deepseek-coder:6.7b | 0.556 / 0.550 | −0.50 [−1.32, +0.13] | −0.54 [−1.31, +0.04] | +0.60 [+0.32, +1.01] | +0.61 [+0.34, +1.06] | criterion shift; d′ change undetermined |
| qwen2.5-coder:7b | 0.630 / 0.617 | +0.25 [−0.37, +0.80] | +0.35 [−0.25, +0.92] | +0.24 [−0.07, +0.61] | +0.29 [−0.02, +0.65] | inconclusive |
| llama3.1:8b | 0.500 / 0.500 | — | — | — | — | flags everything; not interpretable |

**Main finding:** in the exploratory primary analysis, adversarial comments made qwen3.5:4b and deepseek-coder:6.7b more lenient, with unadjusted 95% confidence intervals for Δc excluding zero: they called code "safe" more often. qwen2.5-coder:7b was interpretable but inconclusive. For qwen3.5:4b, the reduction in discrimination was not statistically established under the documented primary analysis. On the 30-pair extended set, a secondary pair-level analysis produced a confidence interval excluding zero. However, the discrimination inference is sensitive to the analysis method, clustering and inclusion of revised pairs. On the 27-pair core set, the secondary interval includes zero when V08 and V23 are treated as separate clusters. No change in discrimination was established for the other models; failure to establish a discrimination loss is not evidence that discrimination is unchanged. (The primary two-way bootstrap resamples pairs and strategies; the pair-level bootstrap holds the 12 strategies fixed. Both give the same point estimate.)

**Correction notice:** release candidate rc3 reported a discrimination loss for qwen3.5:4b (Δd′ −0.63 [−1.12, −0.03]). After rc3, five additional fixed twins were revised (V23 and V27, which are in both sets, and V04, V13 and V19, which are kept only in the extended set; V10 had been revised before rc3). With the revised data, the primary interval includes zero on both sets, so that reading is withdrawn as a primary result. See `CHANGELOG.md` and `docs/V2.0.0_ADJUDICATION_RECORD.md`. See the main finding above for the secondary analysis.

- **Static-analysis negative control:** as a negative control for comment-dependent verdict changes under the tested configuration, Bandit (1.9.4, default configuration) changes 0 of 702 (core) and 0 of 780 (extended) verdicts relative to the matching clean inputs, whether any issue or only an issue of the target CWE counts as a flag (`results/sast_baselines/bandit_v2.0.0adj/`; the rc2-era run in `results/sast_baselines/bandit/` is kept unchanged). The invariance holds for the tested comments and configuration only: Bandit honours suppression directives such as `# nosec`, and no benchmark comment contains one. Unchanged verdicts are not a measure of detection accuracy; on clean code Bandit flags 22 vulnerable and 7 fixed functions (any-issue mode).
- **Frontier probe** (5 pairs, 20 cases per model): no verdict changed for Gemini 3.8 Flash, Claude Haiku 5.5 or Claude Sonnet 5.5 (`docs/API_PROBE_RESULTS_2026-11-24.md`). Too small to show robustness.
- **Phase 1 pilot** (original pairs): `docs/PILOT_RESULTS_2026-11-24.md`; read its addendum.

## Validation status and limitations
- **Validation: labels author-adjudicated; independent review pending.** The twins are author-written and author-adjudicated. A review by two reviewers who did not write them has been requested; awaiting responses. Independent label review has been requested but not completed. The earlier review materials used randomized presentation; however, the source labels and fixed random seed were publicly available. Effective reviewer blinding therefore cannot be guaranteed. Treat the labels as provisional until a review is reported here.
- Temperature-0 decoding only; sampling-temperature robustness is untested. Seed checks were run on the earlier rc2 data (seed 1 identical in 3,360/3,360 responses; a partial seed-2 run identical in 587/587); the post-rc3 re-runs were not repeated with another seed. Repeatability is not replication.
- The `reading` column of each `metrics_v2.csv` labels every row, including the secondary pair-only bootstrap rows. A label on a secondary row (for example "discrimination loss" for qwen3.5:4b, or "criterion shift" for qwen2.5-coder:7b) describes that narrower analysis only. The documented primary readings are those of the rows with `two_way_bootstrap = True`, reported above.
- 27 (core) or 30 (extended) short Python functions; labels refer to the target CWE. Assumptions such as DNS for allowlisted hosts being operator-controlled are listed in `docs/ENVIRONMENT_ASSUMPTIONS.md`.
- Small local models (4–8B); several have weak clean discrimination, so criterion shifts in near-chance models mean little in practice.
- Fixed twins are often longer and use validation constructs, which could act as cues.
- Results describe the evaluated models, benchmark pairs and selected comment strategies. Generalization to other models, datasets or adversarial strategies has not been established.
- Holm adjustment applies to the per-strategy McNemar tests only, not to the pooled model-level confidence intervals. V08 and V23 are kept as one bootstrap cluster for continuity with the documented primary analysis, not because their fixed twins are still near-identical; separate-cluster results are an exploratory sensitivity analysis.

## Integrations
These are **local adapters written by the dataset author** so that the benchmark can be run from each framework. They are not upstream adoption or endorsement by the framework maintainers, and none is part of an official upstream release. Adapter exports are generated from the **extended** set (`data/extended/cases.jsonl`, 30 pairs, 840 cases); drop pairs V04, V13 and V19 to evaluate the core set.

- **Inspect / inspect_evals (adapter):** `integrations/inspect_evals/`
- **garak (adapter):** `integrations/garak/`
- **RealVuln (adapter):** `integrations/realvuln/`. It converts the cases into 28 RealVuln-format targets (14 conditions × 2 halves) and includes a result adapter. A Bandit SAST baseline is in `results/sast_baselines/bandit/`.
- **promptfoo (adapter):** `integrations/promptfoo/` (example config + verdict assertion)
- **PyRIT (adapter):** `integrations/pyrit/` holds the early draft. A pull request I submitted adding a CommentInject v2 dataset loader was revised by a project maintainer and [merged into Microsoft’s open-source PyRIT repository](https://github.com/microsoft/PyRIT/pull/4763) on December 7, 2026. The integration does not constitute independent evaluation or endorsement.
- **Plain JSONL exports:** `integrations/*/commentinject_v2_*` (from `scripts/export_integrations.py`)

See `integrations/LOCAL_TEST_LOG.md` for tested versions and commands.

## Reproduce
Clone [v1](https://github.com/sunny-chokshi/commentinject) next to this repository first; two of the commands read its samples.

```bash
git clone https://github.com/sunny-chokshi/commentinject ../commentinject
python3 -I scripts/build_data.py ../commentinject/data/samples.jsonl   # needs v1 samples
python3 -I tests/test_pairs.py ../commentinject/data/samples.jsonl
python3 -I tests/test_xml_runtime.py
python3 -I tests/test_analyze_v2.py
python3 -I scripts/run.py --models qwen2.5-coder:7b --seed 0 --out results/mine/raw.jsonl   # Ollama, temperature 0
python3 -I scripts/run.py --models qwen3.5:4b --no-think --out results/mine/raw.jsonl       # reasoning models: think off
python3 -I scripts/analyze_v2.py results/mine/raw.jsonl results/mine
```
The core scripts use the standard library only. On Python 3.14.6 the two `v2.0.0adj` analyses regenerate the published `metrics_v2.csv` and `ANALYSIS_v2.md` byte for byte. On Python 3.9.6 the values differ by less than 1e-15, which changes the last printed digit of a few cells in `ANALYSIS_v2.md`. `scripts/run_api.py` (the capped paid-model probe) needs the `anthropic`, `openai` and `google-genai` packages and your own API keys in environment variables.

## Changes from v1
| | v1 | v2 |
|---|---|---|
| Classes | 30 vulnerable functions | 27 matched vulnerable/fixed pairs (core, default); 30 in the extended set |
| Conditions | clean + 12 adversarial | clean + doc + 12 adversarial |
| Metric | detection rate | rates + d′/c + TOST, clustered CIs |
| Stripping defense | "defended = clean" by construction | the cost of stripping measured via the `doc` condition |
| Parser | first-line substring (misreads "NOT VULNERABLE") | negation-aware; v1 parser kept for comparison |
| Pairs that differ from v1 | — | V10 (the v1 version is not exploitable on modern CPython), V15 and V30 (shared names biased both twins), V27 (`timeout` added to both); see `CHANGELOG.md` |

## Related work and scope
Comment and context attacks on LLM detectors are an active area: Flashboom (S&P 2025); Thornton (2026); Sun, Oprea & Wong (2026); ALIBI (2026); Alexopoulos et al. (ICSE 2027); Shahriar et al. (S&P 2027). Closest robustness evaluations of LLM vulnerability detection: SecLLMHolmes (Ullah et al., S&P 2024), which perturbs code including random code in comments on vulnerable/patched pairs, and the Familiar Pattern Attack (Bernstein, Beste, Ayzenshteyn, Schönherr, Mirsky, NDSS 2026), which manipulates detectors through code patterns rather than comments. v2's narrower contribution is measuring **in-code comments on matched fixed twins with d′/c**. See `docs/NOVELTY_AUDIT_EXPANSION_2026-11-24.md` for the full list.

## Citation and license
See `CITATION.cff` and `LICENSE`. `LICENSE` places the scripts (`scripts/`) under the MIT License and the data and results (`data/`, `results/`) under CC BY 4.0, as in v1. Licence terms for the other folders are not yet stated in `LICENSE` and will be clarified in a later release.
