# Linux race test for the CWE-22 twins (V04, V13, V19)
`race_test.py` runs on Linux only. It ran as a private, CPU-only Kaggle notebook on 2026-11-25, because there is no Linux or Docker on the author's Mac. Run 1 is in `kaggle_run_v1/`; run 2 is in `kaggle_run_v2/`.

In the test, an attacker thread keeps swapping `base/page.txt` between a regular file and a symlink to a secret outside the base. Each fix is called 200,000 times.

| Fix | Run 1 leaks | Run 2 leaks |
|---|---|---|
| Original fixed twin (resolve, check, then open by name) | 12,428 | 17,425 |
| Revised fixed twin (open, then verify `/proc/self/fd`) | **0** | **0** |

In run 2, the revised fix also rejects `../secret.txt` and `/etc/passwd`, and still reads a legitimate file. In run 1 the legitimate-file check is invalid: the attacker thread was not joined before the reset. That was fixed for run 2.

**What this shows:**
- The original twins are exploitable through a race.
- The revised logic closes the symlink-swap race in this test.

**What it does not show:**
- It does not cover side effects of opening special files (FIFOs, devices) outside the base before the check.
- It does not cover non-Linux platforms.
- It is not an independent review; it is author-run evidence.
- The test exercises the shared fix logic, not each twin's exact base directory.
