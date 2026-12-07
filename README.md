# Assignment 1: Detecting Scientific Conflicts with Prompting

Engineering with Generative AI, Winter Semester 2026/27.

The project gives an LLM the abstracts of two papers that disagree and asks it to name the conflict
as JSON (`conflicting_claim`, `conflict_type`, `explanation`). Three prompting strategies are compared
on three paper pairs and scored against hand-written gold labels.

## Paper pairs

| Pair | Paper A | Paper B | Gold conflict type |
|---|---|---|---|
| 1 | Self-Refine (Madaan et al., NeurIPS 2023) | Large Language Models Cannot Self-Correct Reasoning Yet (Huang et al., 2024) | methodological_disagreement |
| 2 | Rethinking the Role of Demonstrations (Min et al., EMNLP 2022) | Ground-Truth Labels Matter (Yoo et al., EMNLP 2022) | contradictory_results |
| 3 | MDPFuzz (Pang et al., ISSTA 2022) | Policy Testing with MDPFuzz, Replicability Study (Mazouni et al., ISSTA 2024) | replication_failure |

Full bibliographic details, evidence and explanations are in `gold/`.

## Layout

```
gold/            gold-label JSON, one file per pair
data/            abstracts used as model input (pairN_paper_a.txt, pairN_paper_b.txt)
src/prompts.py   all prompts (zero_shot, structured, few_shot)
src/run_experiments.py   runs every strategy on every pair
src/evaluate.py          compares outputs with the gold labels
outputs/         raw model JSON, one file per pair and strategy, plus run_log.jsonl
results/         results.csv and results.md (written by evaluate.py)
manual_scores.json   manual scores for claim correctness and explanation quality
RUBRIC.md        how the manual scores were assigned
report/          the two-page report (PDF)
```

## Reproduce

1. Install: `python -m venv .venv`, activate it, then `pip install -r requirements.txt`.
2. Set an API key: `export ANTHROPIC_API_KEY=...` (or `OPENAI_API_KEY`).
3. Check the abstracts in `data/` (see `data/README.md` for the sources).
4. Run the experiments, using the same model for every run:
   `python src/run_experiments.py --provider anthropic --model <model-id>`
   This writes `outputs/<pair_id>__<strategy>.json` for all 9 combinations and logs every prompt and
   response in `outputs/run_log.jsonl`. Temperature is 0. Existing outputs are skipped; use `--force` to redo them.
   `--provider mock` runs the pipeline without an API call.
5. Score: `python src/evaluate.py --show` prints gold and model answers side by side.
   Fill in `manual_scores.json`, then run `python src/evaluate.py` to write `results/results.md`.

Model used for the reported results: **Claude Opus 5.5, 7 December 2026, through the claude.ai chat interface, not through the API.** No API key was available, so `run_experiments.py` was not run against a live model. Each of the 9 prompts that `src/prompts.py` builds was given to Claude in a chat session, and the JSON replies were saved by hand to `outputs/`. `outputs/run_log.jsonl` records the exact prompts and replies. With an API key, `python src/run_experiments.py --provider anthropic --model <model-id> --force` regenerates the outputs through the script.

## Tools

AI assistants used (details in the report): **Claude (Anthropic), for help with the code, for filling in the abstracts, for producing the model answers (see above) and for drafting the report. The gold labels and manual scores were checked by the author.**
# Engineering-with-GenAI
