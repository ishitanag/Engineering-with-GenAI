---
title: "Assignment 1: Detecting Scientific Conflicts with Prompting"
subtitle: "Engineering with Generative AI, WS 2026/27 · Nag · Student ID 434198"
geometry: margin=1.6cm
fontsize: 10pt
---

**1. Paper pairs and why they conflict.** I looked for papers that directly respond to an earlier result: replication studies and re-examinations in machine learning and software testing. All six papers are open-access PDFs. Full details are in `gold/`.

- **Pair 1:** Self-Refine (Madaan et al., NeurIPS 2023) vs *LLMs Cannot Self-Correct Reasoning Yet* (Huang et al., ICLR 2024). A reports large gains from self-feedback. B finds that intrinsic self-correction does not help reasoning and often hurts once oracle stopping labels, a weak first prompt and unequal call budgets are removed. Gold: *methodological_disagreement*.
- **Pair 2:** *Rethinking the Role of Demonstrations* (Min et al., EMNLP 2022) vs *Ground-Truth Labels Matter* (Yoo et al., EMNLP 2022). A finds random demonstration labels barely hurt in-context learning. B finds label correctness matters substantially on many datasets. Gold: *contradictory_results*.
- **Pair 3:** MDPFuzz (Pang et al., ISSTA 2022) vs *Policy Testing with MDPFuzz (Replicability Study)* (Mazouni et al., ISSTA 2024). A's ablation says GMM coverage guidance finds more crashes. B's reproduction and re-implementation find the ablated fuzzer is as good or better in most cases. Gold: *replication_failure*.

**2. Prompts.** The same system prompt is used for every run: *"You are an expert research analyst who compares scientific papers… Identify the main point on which they disagree. Respond with a single valid JSON object only."* Every user prompt ends with the same output specification: the three keys, the six allowed `conflict_type` values and a one-line definition of each. The two abstracts are labelled `=== PAPER A ===` and `=== PAPER B ===`. Only the abstracts are used, and they are identical across strategies. Full prompts are in `src/prompts.py`.

- **zero_shot:** "Below are the abstracts of two scientific papers. Decide what the main conflict between them is." Then the abstracts and the output specification.
- **structured:** asks the model to work through five steps before answering: (1) the shared research question, (2) A's claim and evidence, (3) B's claim and evidence, (4) whether the claims truly contradict or differ because of methods, definitions, populations, conditions or time, (5) the single best type, based only on the texts.
- **few_shot:** one invented worked example (Method X gains 6 points; a later re-evaluation with a stronger, equally tuned baseline finds no gain, labelled *replication_failure*), then the real task.

**How the answers were produced (disclosure).** I had no API key. Each of the 9 prompts built by `src/prompts.py` was given to Claude Opus 5.5 in a claude.ai chat session, one prompt at a time, and the replies were saved as JSON in `outputs/`. The exact prompts and replies are in `outputs/run_log.jsonl`. The pipeline (`run_experiments.py`) supports the Anthropic and OpenAI APIs and reproduces the outputs with a key. The model was not run at temperature 0 through the script, so results may differ slightly on a rerun.

**3. Results.** Type is an exact match with the gold label. Claim and explanation (1–5) are scored by hand using `RUBRIC.md`.

| Pair | Strategy | Predicted type | Type | Claim | Expl. |
|---|---|---|:-:|:-:|:-:|
| 1 | zero_shot | contradictory_results | no | yes | 2 |
| 1 | structured | definition_scope_mismatch | no | yes | 3 |
| 1 | few_shot | contradictory_results | no | yes | 2 |
| 2 | zero_shot | contradictory_results | yes | yes | 3 |
| 2 | structured | methodological_disagreement | no | yes | 4 |
| 2 | few_shot | contradictory_results | yes | yes | 3 |
| 3 | zero_shot | replication_failure | yes | yes | 4 |
| 3 | structured | replication_failure | yes | yes | 4 |
| 3 | few_shot | replication_failure | yes | yes | 4 |

| Strategy | Type accuracy | Claim correct | Mean expl. | Valid JSON |
|---|:-:|:-:|:-:|:-:|
| zero_shot | 2/3 | 3/3 | 3.00 | 3/3 |
| structured | 1/3 | 3/3 | 3.67 | 3/3 |
| few_shot | 2/3 | 3/3 | 3.00 | 3/3 |

Every strategy found the right point of disagreement. Structured prompting gave the best explanations, because step 4 pushed the model to ask *why* the results differ. It had the lowest exact type accuracy, because it moved away from "contradictory" even where my gold label keeps it. With three pairs, these differences are anecdotal, not significant.

**4. Failure case: pair 1.** All three strategies got the type wrong. Zero-shot and few-shot called it *contradictory_results*, and structured called it *definition_scope_mismatch*. The gold is *methodological_disagreement*. The likely cause is that the reason for the conflict is not in either abstract. Huang et al.'s explanation of Self-Refine's gains (oracle labels deciding when to stop, an initial Constrained Generation prompt missing the "include all concepts" requirement, more model calls than the baseline) is in Sections 3–5 and Table 8 of the full paper. Its abstract only states the conclusion for reasoning. From the abstracts alone, the model sees "improves" vs "struggles/degrades" and reports a contradiction. The structured prompt did notice the task-scope difference (seven mostly generation tasks vs reasoning only). That difference is real, but it is secondary in my gold label. Few-shot did not help: the worked example is a re-evaluation story, but Huang et al.'s abstract never says it re-runs Self-Refine, so the model had no textual hook to apply the pattern. A smaller failure is pair 2 with the structured prompt, labelled *methodological_disagreement*. This is a defensible neighbour of the gold label, since Yoo et al. say the effect "depends on the experimental configuration". It shows that the category boundaries in the brief overlap.

**5. Can a conflict be identified from abstracts alone?** Partly. The *existence* of a conflict and the *claim* were always identifiable (9/9). Abstracts usually state the headline finding, and replication papers (pair 3) even name the earlier work and the claim they test. What abstracts miss is the *reason*: the experimental details that turn an apparent contradiction into a methodological or scope disagreement. For pair 1, these are the oracle labels, prompt design and compute budget. For pair 2, they are Direct vs Channel inference, accuracy vs macro-F1 and per-dataset vs averaged results. For pair 3, they are the code/paper mismatches and the runtime cost of coverage. The evidence is in method sections, tables and appendices. Retrieving those passages is the task for RAG in Assignment 2.

**6. AI tools used.** I used Claude (claude.ai) to help read the papers, draft the gold-label JSON files, write the code in this repository and draft this report. Claude also produced the 9 model answers in a chat session, as disclosed in Section 2. I checked the gold labels against the PDFs, and checked the model outputs, the scores and the report before submitting.
