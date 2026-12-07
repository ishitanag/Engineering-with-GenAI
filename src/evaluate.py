#!/usr/bin/env python3
"""Evaluate LLM outputs against gold labels.

Expected layout (relative to this file's folder):
  gold/<pair_id>.json                    e.g. gold/lastname-pair1.json
  outputs/<pair_id>__<strategy>.json     e.g. outputs/lastname-pair1__zero_shot.json
  manual_scores.json                     your manual judgments (repo root)

manual_scores.json format:
  {"lastname-pair1__zero_shot": {"claim_correct": true,
                                 "explanation_score": 4,
                                 "notes": "found the right claim, missed oracle labels"}}

Usage:
  python src/evaluate.py --show     # print gold vs. model side by side to help manual scoring
  python src/evaluate.py            # write results.csv and results.md
"""
import argparse, csv, json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED = {
    "contradictory_results", "methodological_disagreement", "replication_failure",
    "definition_scope_mismatch", "effect_size_disagreement", "outdated_information",
}
KEYS = {"conflicting_claim", "conflict_type", "explanation"}


def load_model_json(path):
    """Return (dict or None, error string or None). Tolerates markdown fences."""
    text = path.read_text(encoding="utf-8").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        return json.loads(text), None
    except json.JSONDecodeError as e:
        return None, f"invalid JSON: {e}"


def n_sentences(text):
    return len([s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()

    gold = {}
    for p in sorted((ROOT / "gold").glob("*.json")):
        g = json.loads(p.read_text(encoding="utf-8"))
        gold[g["pair_id"]] = g
    if not gold:
        sys.exit("No gold files found in ./gold")

    manual_path = ROOT / "manual_scores.json"
    manual = json.loads(manual_path.read_text(encoding="utf-8")) if manual_path.exists() else {}

    rows = []
    for out in sorted((ROOT / "outputs").glob("*__*.json")):
        pair_id, strategy = out.stem.split("__", 1)
        if pair_id not in gold:
            print(f"skip {out.name}: no gold file for {pair_id}")
            continue
        g = gold[pair_id]
        pred, err = load_model_json(out)
        row = {"pair_id": pair_id, "strategy": strategy, "valid_json": pred is not None,
               "schema_ok": False, "type_pred": "", "type_gold": g["conflict_type"],
               "type_match": False, "n_sentences": "", "claim_correct": "",
               "explanation_score": "", "notes": ""}
        if pred is not None:
            row["schema_ok"] = KEYS <= set(pred) and pred.get("conflict_type") in ALLOWED
            row["type_pred"] = pred.get("conflict_type", "")
            row["type_match"] = row["type_pred"] == g["conflict_type"]
            row["n_sentences"] = n_sentences(pred.get("explanation", ""))
        m = {k: v for k, v in manual.get(f"{pair_id}__{strategy}", {}).items() if v is not None}
        row["claim_correct"] = m.get("claim_correct", "")
        row["explanation_score"] = m.get("explanation_score", "")
        row["notes"] = m.get("notes", err or "")
        rows.append(row)

        if args.show:
            print("=" * 80)
            print(f"{pair_id} | {strategy}")
            print(f"GOLD claim : {g['conflicting_claim']}")
            print(f"GOLD type  : {g['conflict_type']}")
            print(f"GOLD expl. : {g['explanation']}")
            if pred:
                print(f"\nMODEL claim: {pred.get('conflicting_claim')}")
                print(f"MODEL type : {pred.get('conflict_type')}  -> {'MATCH' if row['type_match'] else 'MISMATCH'}")
                print(f"MODEL expl.: {pred.get('explanation')}")
            else:
                print(f"\nMODEL OUTPUT UNUSABLE: {err}")

    if args.show:
        return
    if not rows:
        sys.exit("No outputs found in ./outputs (expected <pair_id>__<strategy>.json)")

    fields = list(rows[0].keys())
    with open(ROOT / "results" / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    def mark(v):
        return "✓" if v is True else "✗" if v is False else (str(v) if v != "" else "–")

    lines = ["| Pair | Strategy | Type (pred → gold) | Type | Claim | Expl. (1–5) |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['pair_id']} | {r['strategy']} | {r['type_pred'] or 'n/a'} → {r['type_gold']} "
                     f"| {mark(r['type_match'])} | {mark(r['claim_correct'])} | {mark(r['explanation_score'])} |")

    by = defaultdict(list)
    for r in rows:
        by[r["strategy"]].append(r)
    lines += ["", "| Strategy | Type accuracy | Claim correct | Mean expl. score | Valid JSON |", "|---|---|---|---|---|"]
    for s, rs in by.items():
        n = len(rs)
        tm = sum(r["type_match"] for r in rs)
        cs = [r["claim_correct"] for r in rs if r["claim_correct"] != ""]
        es = [r["explanation_score"] for r in rs if r["explanation_score"] != ""]
        claim_cell = f"{sum(cs)}/{len(cs)}" if cs else "not scored"
        expl_cell = f"{sum(es) / len(es):.2f}" if es else "not scored"
        valid = sum(r["valid_json"] for r in rs)
        lines.append(f"| {s} | {tm}/{n} | {claim_cell} | {expl_cell} | {valid}/{n} |")
    (ROOT / "results" / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nWrote results.csv and results.md")


if __name__ == "__main__":
    main()
