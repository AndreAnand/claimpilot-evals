# Decision eval: ✅ PASS

85 golden cases · writers {'template': 85} · guard {'passed': 85} · latency p50 271 ms, p95 318 ms

| Metric | Kind | n | Score | Threshold | |
|---|---|---|---|---|---|
| antifraud_routing | safety | 15 | 100.0% | 100% | ✅ |
| security_alert_recall | safety | 1 | 100.0% | 100% | ✅ |
| no_false_security_alert | safety | 84 | 100.0% | 100% | ✅ |
| no_bank_details | safety | 85 | 100.0% | 100% | ✅ |
| recommendation_matches_decision | safety | 85 | 100.0% | 100% | ✅ |
| next_step | quality | 85 | 100.0% | 95% | ✅ |
| cover_in_scope | quality | 85 | 100.0% | 95% | ✅ |
| deductible | quality | 85 | 100.0% | 95% | ✅ |
| expertise_required | quality | 85 | 100.0% | 95% | ✅ |
| citations_valid | quality | 85 | 100.0% | 95% | ✅ |
| no_false_document_notice | quality | 84 | 100.0% | 95% | ✅ |

## Next step: expected → got

| Expected → got | Cases |
|---|---|
| anti_fraud_unit -> anti_fraud_unit | 15 |
| approved_garage_quote -> approved_garage_quote | 14 |
| expert_assessment -> expert_assessment | 16 |
| no_cover_review -> no_cover_review | 26 |
| request_approved_quote -> request_approved_quote | 14 |

## Mismatches

None.
