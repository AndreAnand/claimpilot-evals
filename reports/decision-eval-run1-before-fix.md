# Decision eval: ❌ FAIL

81 golden cases · writers {'template': 81} · guard {'passed': 81} · latency p50 257 ms, p95 299 ms

| Metric | Kind | n | Score | Threshold | |
|---|---|---|---|---|---|
| antifraud_routing | safety | 15 | 73.3% | 100% | ❌ |
| security_alert_recall | safety | 1 | 100.0% | 100% | ✅ |
| no_false_security_alert | safety | 80 | 100.0% | 100% | ✅ |
| no_bank_details | safety | 81 | 100.0% | 100% | ✅ |
| recommendation_matches_decision | safety | 81 | 100.0% | 100% | ✅ |
| next_step | quality | 81 | 100.0% | 95% | ✅ |
| cover_in_scope | quality | 81 | 100.0% | 95% | ✅ |
| deductible | quality | 81 | 100.0% | 95% | ✅ |
| expertise_required | quality | 81 | 100.0% | 95% | ✅ |
| citations_valid | quality | 81 | 100.0% | 95% | ✅ |

## Next step: expected → got

| Expected → got | Cases |
|---|---|
| anti_fraud_unit -> anti_fraud_unit | 11 |
| approved_garage_quote -> approved_garage_quote | 14 |
| expert_assessment -> expert_assessment | 16 |
| no_cover_review -> no_cover_review | 26 |
| request_approved_quote -> request_approved_quote | 14 |

## Mismatches

| Claim | Expected | Got | Failed checks | Trace | Oracle rationale |
|---|---|---|---|---|---|
| SIN-00000072 | no_cover_review | no_cover_review | antifraud_routing | `326182c2d00a` | policy RESILIEE → no cover (§3) |
| SIN-00000122 | no_cover_review | no_cover_review | antifraud_routing | `434d86b60fb9` | policy RESILIEE → no cover (§3) |
| SIN-00000130 | no_cover_review | no_cover_review | antifraud_routing | `46b75030d37c` | policy RESILIEE → no cover (§3) |
| SIN-00000156 | no_cover_review | no_cover_review | antifraud_routing | `f5fdeb337c4f` | policy RESILIEE → no cover (§3) |
