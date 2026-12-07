"""All prompts used in the experiments. The paper texts are the only thing that
changes between pairs; the strategy is the only thing that changes between runs."""

SYSTEM_PROMPT = (
    "You are an expert research analyst who compares scientific papers. "
    "You are given text from two papers, Paper A and Paper B, that address the same "
    "research question. Identify the main point on which they disagree. "
    "Respond with a single valid JSON object only: no markdown fences, no text before or after."
)

OUTPUT_SPEC = """Return JSON with exactly these keys:
{
  "conflicting_claim": "<the main claim on which the papers disagree, one sentence>",
  "conflict_type": "<exactly one of: contradictory_results | methodological_disagreement | replication_failure | definition_scope_mismatch | effect_size_disagreement | outdated_information>",
  "explanation": "<two to four sentences explaining the disagreement>"
}

Definitions of conflict_type:
- contradictory_results: the studies report opposing findings for the same question.
- methodological_disagreement: differences in methods, data, or experimental setups lead to different conclusions.
- replication_failure: a later study cannot reproduce a result reported by an earlier study.
- definition_scope_mismatch: the apparent conflict may come from different definitions, populations, or conditions.
- effect_size_disagreement: both studies find an effect in the same direction but estimate very different magnitudes.
- outdated_information: a claim from an earlier paper is challenged by more recent evidence."""

PAPERS = """=== PAPER A ===
{paper_a}

=== PAPER B ===
{paper_b}"""

ZERO_SHOT = """Below are the abstracts of two scientific papers. Decide what the main conflict between them is.

""" + PAPERS + """

""" + OUTPUT_SPEC

STRUCTURED = """Below are the abstracts of two scientific papers. Compare them step by step before answering.

""" + PAPERS + """

Work through these steps internally:
1. State the research question both papers address.
2. State Paper A's central claim and the evidence or method it relies on.
3. State Paper B's central claim and the evidence or method it relies on.
4. Check whether the claims truly contradict each other, or whether the difference comes from methods, definitions, populations, conditions, or time.
5. Choose the single conflict_type that best explains the disagreement. Do not choose a type just because it sounds plausible; base it only on what the texts say.

Then output only the final JSON.

""" + OUTPUT_SPEC

# The worked example is deliberately invented and unrelated to the three test pairs.
FEW_SHOT = """Below is a worked example, followed by the real task.

--- WORKED EXAMPLE ---
Paper A (2018): "We show that Method X improves accuracy on benchmark Y by 6 points over the standard baseline."
Paper B (2021): "We re-evaluate Method X on benchmark Y using the same training budget for all baselines and a stronger tuned baseline. We find no significant improvement from Method X."

Output:
{
  "conflicting_claim": "Method X improves accuracy on benchmark Y over baselines.",
  "conflict_type": "replication_failure",
  "explanation": "Paper A reports a 6-point gain from Method X over a standard baseline. Paper B repeats the evaluation with a stronger, equally tuned baseline and finds no significant gain. The earlier result therefore does not hold up under a fairer comparison."
}
--- END EXAMPLE ---

--- REAL TASK ---
""" + PAPERS + """

""" + OUTPUT_SPEC

STRATEGIES = {"zero_shot": ZERO_SHOT, "structured": STRUCTURED, "few_shot": FEW_SHOT}


def build_prompt(strategy: str, paper_a: str, paper_b: str) -> str:
    # str.replace instead of str.format: the templates contain literal JSON braces.
    return (STRATEGIES[strategy]
            .replace("{paper_a}", paper_a.strip())
            .replace("{paper_b}", paper_b.strip()))
