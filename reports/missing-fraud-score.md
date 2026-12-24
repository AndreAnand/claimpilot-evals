# Fraud lookup broken: before and after

2026-12-24 · 85 golden cases, 15 of them with a fraud score of 50 or more · template writer

Services ran natively (Postgres 16, Toolbox 1.20.0, the claims connector, the agent), not in Docker. The fraud query was broken in the real database, then restored.

- **Query error:** `SELECT` on `marts.int_fraud_signals` revoked from `copilot_readonly`.
- **No rows:** the view replaced by one that returns nothing.

| Fraud lookup | Agent | The 15 suspicious cases | Notes with a fraud warning |
|---|---|---|---|
| Healthy | before | anti-fraud unit 15 | 0/85 |
| Healthy | after | anti-fraud unit 15 | 0/85 |
| Query error | before | **no-cover review 9, expert assessment 3, settle on quote 2, request quote 1** | 85/85 |
| Query error | after | manual fraud check 15 | 85/85 |
| No rows | before | **no-cover review 9, expert assessment 3, settle on quote 2, request quote 1** | **0/85** |
| No rows | after | manual fraud check 15 | 85/85 |
| Restored | after | anti-fraud unit 15 | 0/85 |

"Before" is `claimpilot-agent` main at 4b0154d; "after" is [pull request #6](https://github.com/AndreAnand/claimpilot-agent/pull/6) at 7f59d2e. With the lookup broken, the fixed agent sends all 85 cases to the manual check: no other step is safe without the score.
