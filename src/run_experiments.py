#!/usr/bin/env python3
"""Run every prompting strategy on every paper pair and save the raw model JSON.

Examples:
  python src/run_experiments.py --provider anthropic --model <model-id>
  python src/run_experiments.py --provider openai --model <model-id>
  python src/run_experiments.py --provider mock          # dry run, no API call

API keys are read from the environment: ANTHROPIC_API_KEY or OPENAI_API_KEY.
Outputs:  outputs/<pair_id>__<strategy>.json   (one file per run)
Log:      outputs/run_log.jsonl                (prompt, model, settings, raw response)
"""
import argparse, json, re, sys, time
from datetime import datetime, timezone
from pathlib import Path

from prompts import SYSTEM_PROMPT, STRATEGIES, build_prompt

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER = "PASTE_ABSTRACT_HERE"
MOCK_REPLY = json.dumps({
    "conflicting_claim": "mock claim",
    "conflict_type": "contradictory_results",
    "explanation": "Mock explanation. Used only to test the pipeline.",
})


def call_llm(provider, model, system, user, temperature):
    """Return (text, temperature_actually_used)."""
    if provider == "mock":
        return MOCK_REPLY, temperature

    if provider == "anthropic":
        import anthropic
        client = anthropic.Anthropic()

        def go(temp):
            kwargs = dict(model=model, max_tokens=1000, system=system,
                          messages=[{"role": "user", "content": user}])
            if temp is not None:
                kwargs["temperature"] = temp
            msg = client.messages.create(**kwargs)
            return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    elif provider == "openai":
        from openai import OpenAI
        client = OpenAI()

        def go(temp):
            kwargs = dict(model=model, messages=[{"role": "system", "content": system},
                                                 {"role": "user", "content": user}])
            if temp is not None:
                kwargs["temperature"] = temp
            return client.chat.completions.create(**kwargs).choices[0].message.content
    else:
        sys.exit(f"unknown provider: {provider}")

    try:
        return go(temperature), temperature
    except Exception as e:  # some models reject a temperature setting
        if "temperature" in str(e).lower():
            print("  model rejected temperature; retrying with the default", file=sys.stderr)
            return go(None), None
        raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", required=True, choices=["anthropic", "openai", "mock"])
    ap.add_argument("--model", default="mock")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--strategies", nargs="+", default=list(STRATEGIES), choices=list(STRATEGIES))
    ap.add_argument("--force", action="store_true", help="overwrite existing outputs")
    args = ap.parse_args()

    (ROOT / "outputs").mkdir(exist_ok=True)
    gold_files = sorted((ROOT / "gold").glob("*.json"))
    if not gold_files:
        sys.exit("no gold files in gold/")

    for gf in gold_files:
        pair_id = json.loads(gf.read_text(encoding="utf-8"))["pair_id"]
        key = re.search(r"pair\d+", pair_id).group()
        texts = []
        for side in ("a", "b"):
            path = ROOT / "data" / f"{key}_paper_{side}.txt"
            text = path.read_text(encoding="utf-8").strip()
            if not text or PLACEHOLDER in text:
                sys.exit(f"{path.relative_to(ROOT)} still has no abstract. See data/README.md")
            texts.append(text)

        for strategy in args.strategies:
            out = ROOT / "outputs" / f"{pair_id}__{strategy}.json"
            if out.exists() and not args.force:
                print(f"skip {out.name} (exists)")
                continue
            prompt = build_prompt(strategy, *texts)
            print(f"run  {pair_id} / {strategy}")
            raw, temp_used = call_llm(args.provider, args.model, SYSTEM_PROMPT, prompt, args.temperature)
            out.write_text(raw.strip() + "\n", encoding="utf-8")
            with open(ROOT / "outputs" / "run_log.jsonl", "a", encoding="utf-8") as log:
                log.write(json.dumps({
                    "time": datetime.now(timezone.utc).isoformat(), "provider": args.provider,
                    "model": args.model, "temperature": temp_used, "pair_id": pair_id,
                    "strategy": strategy, "system": SYSTEM_PROMPT, "prompt": prompt, "response": raw,
                }, ensure_ascii=False) + "\n")
            time.sleep(1)


if __name__ == "__main__":
    main()
