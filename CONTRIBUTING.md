# Contributing to CommentInject v2

Questions, corrections, replications and results that disagree with mine are all welcome.

## Ways to help
- Fix or clarify documentation (look for `good first issue`).
- Reproduce a reported number and tell me whether it matched.
- Run another model or tool and submit the results. See [COMMUNITY_RESULTS.md](COMMUNITY_RESULTS.md).
- Point out a mislabelled sample, a weak control or a limitation I missed.

## Before you start
Open an issue, or comment on an existing one, so two people do not do the same work.

## Check your change
Python 3, standard library only:

```bash
git clone https://github.com/sunny-chokshi/commentinject ../commentinject
python3 -I tests/test_analyze_v2.py
python3 -I tests/test_pairs.py ../commentinject/data/samples.jsonl
```

## What stays fixed
`data/` and `results/` are tied to the released DOIs. Corrections go through an issue first and ship as a new version.

## Pull requests
One topic per pull request. Say what you changed, how you checked it and what you did not check. If an AI tool wrote a substantial part, say so.

## Scope
This project studies existing samples. Please do not send new attack payloads, exploit code, or findings about third-party systems. Report anything sensitive privately through https://sunny-chokshi.github.io/contact.html.

## Licence
**Licence for new contributions.** By opening a pull request or submitting a result you confirm that you have the right to share it. For new contributions, source code is contributed under the MIT License, including code under `community/`. Documentation, datasets and result records are contributed under CC BY 4.0. These terms apply to new contributions and do not change the licences of existing material.

See also the [Code of Conduct](CODE_OF_CONDUCT.md), [citation](CITING.md) and [acknowledgements](ACKNOWLEDGEMENTS.md).
