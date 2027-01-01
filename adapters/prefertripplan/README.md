# PreferTripPlan: parity results, oracle results and verifier checks

Evidence for the [PreferTripPlan adapter PR](https://github.com/harbor-index/adapters/pull/170). The parity results are preliminary: the maintainers have not confirmed the setup yet.

| Path | Content |
|---|---|
| `parity/README.md` | Parity scores, and what the archive contains |
| `parity/parity_results.tar.gz` | All records of the parity runs (upstream planner and Codex), the runs that are not counted, and the oracle run of 2027-01-01 on the 217 default tasks |
| `parity/*.json`, `parity/per_task.csv` | Scores per run and per task, also in the archive |
| `oracle/oracle-217.png` | Terminal at the end of the first oracle run on the default 217 tasks (2026-12-28) |
| `oracle/default-217/` | Harbor's `result.json` for that run, and reward and evaluator metrics per trial (`trials.jsonl`) |
| `oracle/full-225/` | The same for all 225 rows, 8 of which score 0, with the terminal output |
| `oracle/infeasible.txt` | Output of `oracle/infeasible.py` for those 8 rows |
| `verifier_checks/nop-18/` | NOP agent on 18 tasks |
| `verifier_checks/differential-450.*` | 450 plans scored by the original evaluator and by the Harbor verifier |
| `verifier_checks/negative-105.jsonl` | 105 plans with deliberate changes, scored both ways |
