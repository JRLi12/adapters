# PreferTripPlan parity and oracle results

Adapter PR: https://github.com/harbor-index/adapters/pull/170

**Preliminary: the maintainers have not confirmed the endpoint, model name and settings.**

| Agent | Model | Metric | Number of Runs | Dataset Size | Original Benchmark Performance | Harbor Adapter Performance |
|---|---|---|---|---|---|---|
| prefertripplan-agentic@2cc9995 | DeepSeek-V4.1-Flash | Final Pass Rate (incl. Preferences) | 3 | 18 tasks (8.3% of 217) | 50.00 ± 6.42 | 44.44 ± 3.21 |
| prefertripplan-agentic@2cc9995 | DeepSeek-V4.1-Flash | Final Pass Rate | 3 | 18 tasks (8.3% of 217) | 50.00 ± 6.42 | 44.44 ± 3.21 |
| prefertripplan-agentic@2cc9995 | DeepSeek-V4.1-Flash | Commonsense Constraint Macro Pass Rate | 3 | 18 tasks (8.3% of 217) | 50.00 ± 6.42 | 48.15 ± 4.90 |
| prefertripplan-agentic@2cc9995 | DeepSeek-V4.1-Flash | Delivery Rate | 3 | 18 tasks (8.3% of 217) | 100.00 ± 0.00 | 100.00 ± 0.00 |
| prefertripplan-agentic@2cc9995 | DeepSeek-V4.1-Flash | Commonsense Constraint Micro Pass Rate | 3 | 18 tasks (8.3% of 217) | 90.74 ± 0.46 | 90.97 ± 1.75 |
| prefertripplan-agentic@2cc9995 | DeepSeek-V4.1-Flash | Hard Constraint Micro Pass Rate | 3 | 18 tasks (8.3% of 217) | 67.46 ± 1.59 | 61.90 ± 4.12 |
| prefertripplan-agentic@2cc9995 | DeepSeek-V4.1-Flash | Preference Constraint Micro Pass Rate | 3 | 18 tasks (8.3% of 217) | 93.33 ± 3.33 | 93.33 ± 1.92 |
| codex@0.180.0 | gpt-6.1-sol | Final Pass Rate (incl. Preferences) | 6 | 18 tasks (8.3% of 217) | 6.48 ± 0.93 | 5.56 ± 0.00 |
| codex@0.180.0 | gpt-6.1-sol | Final Pass Rate | 6 | 18 tasks (8.3% of 217) | 6.48 ± 0.93 | 5.56 ± 0.00 |
| codex@0.180.0 | gpt-6.1-sol | Commonsense Constraint Macro Pass Rate | 6 | 18 tasks (8.3% of 217) | 6.48 ± 0.93 | 5.56 ± 0.00 |
| codex@0.180.0 | gpt-6.1-sol | Delivery Rate | 6 | 18 tasks (8.3% of 217) | 100.00 ± 0.00 | 100.00 ± 0.00 |
| codex@0.180.0 | gpt-6.1-sol | Commonsense Constraint Micro Pass Rate | 6 | 18 tasks (8.3% of 217) | 74.65 ± 0.82 | 74.54 ± 0.39 |
| codex@0.180.0 | gpt-6.1-sol | Hard Constraint Micro Pass Rate | 6 | 18 tasks (8.3% of 217) | 68.25 ± 3.82 | 59.13 ± 2.49 |
| codex@0.180.0 | gpt-6.1-sol | Preference Constraint Micro Pass Rate | 6 | 18 tasks (8.3% of 217) | 96.11 ± 0.56 | 96.11 ± 0.56 |

Percent, mean ± sample SEM. Settings of the upstream planner runs are in `config.yaml`; those of the Codex runs are in the notes of `parity_experiment.json`.

- `original_parity/run-N/TASK/a1/`, `harbor_parity/run-N/TASK/a1/`: one episode each, 108 in total. All are first attempts; none was repeated or removed.
- `results_collection/`: scores per run and task, and the gateway's request log (tokens, latency, errors; no message text).
- `oracle/`: Harbor oracle run on the 217 default tasks, all with reward 1, run on 2027-01-01 with the version of that day.
- `sanity_not_counted/`: the 5-task check per side that ran first.
- `task_110_extra_runs_not_counted/`: ten more runs per side of task 110, all kept; `grades.json` has the results (original 7/10, Harbor 2/10).
- `task_110_extra_runs_2_not_counted/`: twenty more per side (original 8/20, Harbor 4/20); `bodies/` has every request sent to the model.
- `codex/original/`: Codex 0.180.0 with gpt-6.1-sol, original side, from `parity/codex_original.py`. `run-sanity` (5 tasks) is not counted. `run-b2-*` is the second batch; `BATCH2_PLAN.txt` was written before it started.
- `codex/harbor/`: the same on Harbor. The task images had an extra layer with Codex preinstalled, but every trial used Harbor's own installation. In run 1, tasks 18, 21 and 32 failed during installation, before any model call; use `codex-parity-run1-network-reruns` for them. The two pilots are not counted.

Local directories were replaced by `$WORK`, and Codex's opaque encrypted reasoning by `removed`, and the address and name of the OpenAI-compatible API used for Codex by `$CODEX_BASE_URL` and `PROVIDER`. Nothing else in the recorded files was changed. `harbor_parity` was graded before the verifier's error handling was changed; all 108 plans were graded again with the new version and no verdict changed.
