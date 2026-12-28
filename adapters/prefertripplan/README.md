# PreferTripPlan: oracle results and verifier checks

Evidence for the PreferTripPlan adapter PR. Parity has not been run, so there are no parity results here.

| Path | Content |
|---|---|
| `oracle/oracle-217.png` | Terminal at the end of the oracle run on the default 217 tasks |
| `oracle/default-217/` | Harbor's `result.json` for that run, and reward and evaluator metrics per trial (`trials.jsonl`) |
| `oracle/full-225/` | The same for all 225 rows, 8 of which score 0, with the terminal output |
| `oracle/infeasible.txt` | Output of `oracle/infeasible.py` for those 8 rows |
| `verifier_checks/nop-18/` | NOP agent on 18 tasks |
| `verifier_checks/differential-450.*` | 450 plans scored by the original evaluator and by the Harbor verifier |
| `verifier_checks/negative-105.jsonl` | 105 plans with deliberate changes, scored both ways |
