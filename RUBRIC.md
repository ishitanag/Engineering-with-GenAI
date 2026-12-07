# Manual scoring rubric

Score each (pair, strategy) output against your gold file. Put results in `manual_scores.json`
under the key `<pair_id>__<strategy>`. Score before looking at other strategies' outputs for the same pair.

## 1. Conflict type (automatic)
Exact match of `conflict_type` with the gold label. If the model chose a defensible neighbour
(e.g. `contradictory_results` for pair 1), it is still a mismatch; mention this in `notes`.

## 2. Conflicting claim (`claim_correct`: true / false)
true  = the model names the same point of disagreement as the gold claim (wording may differ).
false = it names a different or only a tangential point, or a generic claim ("the papers disagree
        about method performance"), or invents a claim not supported by the abstracts.

## 3. Explanation quality (`explanation_score`: 1-5)
5 = as good as your own reference explanation: right claim, right cause of the disagreement, nothing invented.
4 = correct and useful, but misses one nuance from the gold explanation (e.g. the scope caveat).
3 = broadly right but vague, or the cause of the disagreement is only partly identified.
2 = mostly generic or partly wrong; the main cause is missed or misattributed.
1 = wrong: describes a conflict that is not in the papers, or reverses which paper claims what.

Also record in `notes`: hallucinated numbers or claims, swapped Paper A/B roles,
explanation outside 2-4 sentences, and invalid JSON.
