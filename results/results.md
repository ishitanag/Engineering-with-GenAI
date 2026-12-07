| Pair | Strategy | Type (pred → gold) | Type | Claim | Expl. (1–5) |
|---|---|---|---|---|---|
| nag-pair1 | few_shot | contradictory_results → methodological_disagreement | ✗ | ✓ | 2 |
| nag-pair1 | structured | definition_scope_mismatch → methodological_disagreement | ✗ | ✓ | 3 |
| nag-pair1 | zero_shot | contradictory_results → methodological_disagreement | ✗ | ✓ | 2 |
| nag-pair2 | few_shot | contradictory_results → contradictory_results | ✓ | ✓ | 3 |
| nag-pair2 | structured | methodological_disagreement → contradictory_results | ✗ | ✓ | 4 |
| nag-pair2 | zero_shot | contradictory_results → contradictory_results | ✓ | ✓ | 3 |
| nag-pair3 | few_shot | replication_failure → replication_failure | ✓ | ✓ | 4 |
| nag-pair3 | structured | replication_failure → replication_failure | ✓ | ✓ | 4 |
| nag-pair3 | zero_shot | replication_failure → replication_failure | ✓ | ✓ | 4 |

| Strategy | Type accuracy | Claim correct | Mean expl. score | Valid JSON |
|---|---|---|---|---|
| few_shot | 2/3 | 3/3 | 3.00 | 3/3 |
| structured | 1/3 | 3/3 | 3.67 | 3/3 |
| zero_shot | 2/3 | 3/3 | 3.00 | 3/3 |
