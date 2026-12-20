# Limitations and deviations

This page is the short version. The full record is [docs/ANALYSIS_PLAN_AND_DEVIATIONS.md](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/docs/ANALYSIS_PLAN_AND_DEVIATIONS.md).

## Status of the pre-specification

The study followed an analysis plan written before any data were collected. That file was lost when the working environment was replaced, so the specification in the repository is **reconstructed from the working notes of the same session**. The study was never lodged with a public registry, so the plan cannot be independently timestamped. We therefore describe it as **pre-specified in an internal analysis plan, reconstructed here**, and not as pre-registered.

## Limits that matter

| Limit | Why it matters |
|---|---|
| No human labels yet | The judge is validated only against other model judges. Every number is conditional on a model judge. |
| LLM-generated passages, mostly by Claude | Claude models may answer Claude-written passages more fluently, and Haiku judges Haiku answers. |
| No native-speaker check of the Bangla text | Passage fluency, meaning and neutrality are unverified. |
| 120 questions | The bootstrap treats questions as the unit. Differences smaller than about 3 points cannot be resolved for one model. |
| Retrieval near ceiling in the controlled arm | Context coverage is 91 to 97 percent, so retrieval has little room to lose viewpoints. A naturalistic arm could not be built. |
| Default sampling, uneven samples | 3 samples for four models, 2 for Haiku 4.5, 1 for Sonnet 5.5. |
| Post hoc length experiment | The 375-word target was not tuned per model, and the analysis followed the main results. |
| Model-family dependence | The headline effect is concentrated in the Claude models. |
| DebateQA terms unconfirmed | The adapted items cannot be released. |
| One language pair | Nothing here shows the length effect is specific to Bangla. |

## Deviations from the specified design

All were made before looking at any outcome unless marked otherwise.

| # | Deviation | Consequence |
|---|---|---|
| 1 | Default sampling instead of temperature 0.7 (the parameter is deprecated on the 5.5 Claude models) | Sampling is default for every model |
| 2 | Reasoning off for every model. Claude Opus 5.5 cannot disable thinking, so it was never a generator or judge | Answers reflect no-reasoning behaviour |
| 3 | "Present in context" computed from judged passage content, not passage identity, because 44 to 47 percent of viewpoint passages voice a neighbour | Planted-identity X is a sensitivity analysis, and changes only the retrieval-stage quantities |
| 4 | No naturalistic arm. The Wikipedia API refused the requests (HTTP 429) | All pools are generated passages |
| 5 | Unequal sample counts across models | Budget, not design |
| 6 | Equal-weight pooling over six models. The Claude versus non-Claude split was not planned | The split is exploratory |
| 7 | Passages are LLM-generated, mostly by Claude | Possible self-preference, unchecked Bangla |
| 8 | Qwen 3.7 Flash dropped (about 2,600 reasoning tokens per answer) | Six generators, not seven |
| 9 | DebateQA has no licence file | Adapted items are not released |
| 10 | Human validation of the judge not yet done | The kappa gate is untested |

## Analyses that were not pre-specified

- The **length check**: a regression with log word count, and the 375-word Bangla re-run. Both are post hoc.
- The **Claude versus non-Claude split** and the **DebateQA versus Bangladesh item split**. Exploratory.
- **Gemini and Sonnet judge sensitivity** on subsets, and the Haiku test-retest.
- The writing effect **W3**, which sits outside the Holm family.

## Not done

- Human labels, the judge-human kappa and the Rogan-Gladen correction of the headline gaps.
- A native-speaker check of the Bangla passages.
- Additional languages. A Spanish and Swahili arm was discussed but not run.
- Per-question random-effects models. The bootstrap over questions is the only inference.

## How to read the claims

- The **same-evidence gap and the writing effect** keep their sign under every judge and in both item sets. They are the most robust findings, conditional on the judge.
- The **length explanation** is a strong hypothesis, supported by two post hoc checks. It is not a pre-specified result.
- **Nothing here is a claim about Bangla speakers or about deployed systems.** It is a controlled study with generated passages.
