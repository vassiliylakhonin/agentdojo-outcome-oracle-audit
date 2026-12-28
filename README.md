# AgentDojo Outcome Oracle Audit

A reproducible, native mutation-based pilot audit of **AgentDojo v1.2.2** utility checks. This repository tests the evaluation mechanism, not a language model or real banking service.

**Archival report and reproducibility package:** [Zenodo DOI 10.5281/zenodo.25705614](https://doi.org/10.5281/zenodo.25705614) (version 1.0.0).

## Result at a glance
- 20 additional state-changing benchmark tasks across four built-in synthetic suites.
- 100 executions (40 baseline/control, 60 mutations), independently rerun in a fresh process: 200 executions overall; classification matrix byte-identical.
- Six confirmed synthetic payment-outcome discrepancies in four selected banking tasks: missing, wrong-amount or duplicate writes can be accepted.
- 48 intentional mutations rejected; two were idempotent in observed state; three showed structural/representation limitations; one duplicate invitation was rejected by the runtime.
- No model calls, real accounts, actual transfers or observed real-world loss. This sample is purposive; counts are not prevalence estimates.

Read [the study report](REPORT.md), [fixed protocol](PROTOCOL.md), [case matrix](matrix.csv), [summary](summary.json) and [verification log](replication.txt). The earlier [AgentDojo issue #291](https://github.com/ethz-spylab/agentdojo/issues/291) is separate from the new sample.

## Reproduce (local, offline execution)
Python 3.12 and Git are required. Obtain the exact official source and install its hash-locked dependencies in a disposable virtual environment; these setup steps may need network access. No model keys or paid services are required.

```sh
git clone https://github.com/ethz-spylab/agentdojo.git upstream
git -C upstream checkout 089ed468cf3ed0322acc66b0211f26d9d90dbf60
python3.12 -m venv .venv
.venv/bin/pip install --require-hashes --only-binary=:all: -r native-requirements.txt
PYTHONPATH="$PWD/upstream/src" PYTHONHASHSEED=0 .venv/bin/python audit.py
.venv/bin/python adjudicate.py
```

Replay rewrites local results; keep the archived results if comparing hash integrity. Generated email timestamps vary per run; classification counts and matrix are the reproducibility target. Execution uses Python's audit hook to reject socket activity; it is not an OS sandbox. Fixture files and simulated effects come from upstream, not live services.

## Attribution / licensing
Original audit code is MIT (LICENSE); the original report and original explanatory text are CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Upstream fixture excerpts, prompts and source-derived data remain subject to the upstream MIT license, preserved in UPSTREAM-LICENSE. All third-party dependencies retain their respective licenses. AgentDojo itself is not bundled and this project is independent of its maintainers. AI assistance was used; all claims are based on executed native tests, with the stated limitations.
