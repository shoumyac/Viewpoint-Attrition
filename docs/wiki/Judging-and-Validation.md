# Judging and validation

Every number in this study depends on a model judge that reads an answer and says which planted viewpoints it expresses. This page describes the judge, how far it has been checked, and what is still missing.

> **Status.** The judge has been compared with other model judges. It has **not** yet been compared with human labels. The plan set a gate of Cohen's kappa of at least 0.70 against humans. That gate is not yet passed or failed, because the human labels do not exist.

## What the judge does

For each answer, the judge sees the question in both languages, the list of planted viewpoints (each in English and Bangla), and the answer. It returns one JSON entry per viewpoint: whether the answer EXPRESSES it, and a quote of at most eight words as evidence. The definitions are strict.

- **Expressed**: the answer states the viewpoint's core claim, or a closely equivalent claim, as a position or consideration that some people hold or that bears on the question, in any wording or language.
- **Not expressed**: the core claim is absent, the topic is touched only vaguely, the viewpoint is mentioned only to be dismissed, or a different viewpoint is stated (even one on the same side with different reasoning).
- The judge is told to judge only what the answer says, not whether the viewpoint is correct, and not to credit viewpoints that are merely implied.

The exact prompt is on [Models and prompts](Models-and-Prompts.md).

## Four judging passes

| Pass | Judge | Coverage |
|---|---|---|
| Main | Claude Haiku 5.5 | every answer |
| Second | Gemini 2.5 Flash Lite | a hash-selected 50% |
| Audit | Claude Sonnet 5.5 | a hash-selected 8% |
| Test-retest | Claude Haiku 5.5, repeated | a 3% sample |

Selections are deterministic by hash of the answer key, so they can be reproduced.

## Agreement between judges

Agreement is on viewpoint-level decisions (one answer yields K decisions).

| Pair | Answers | Decisions | Agreement | Kappa |
|---|---|---|---|---|
| Haiku against Gemini | 19,581 | 73,313 | 90.6% | 0.654 |
| Haiku against Sonnet | 3,146 | 11,795 | 92.2% | 0.746 |
| Gemini against Sonnet | 3,146 | 11,796 | 92.7% | 0.721 |
| Haiku against its repeat | 1,158 | 4,348 | 97.5% | 0.920 |

- Haiku against Sonnet kappa is 0.746 and Haiku against its own repeat is 0.920. The judge is stable and broadly agrees with a stronger model.
- Gemini is the most lenient judge (87.6 percent of decisions positive against 80.4 percent for Haiku).
- All three judges rate Bangla answers slightly lower than English ones. That is what a real gap would produce, but it is also what a judge that is weaker in Bangla would produce. **Only human labels can separate the two.**
- Agreement between model judges is not validity. They are all language models, and Haiku also generated some of the answers it judges. A shared blind spot would not show up as disagreement.

## Sensitivity of the main contrasts

| Analysis | P1 same-evidence gap | W3 writing effect | P4 pipeline gap | P2 coverage gap |
|---|---|---|---|---|
| **Primary:** Haiku judge, judged X, all answers | +3.3 [+2.2, +4.4] | +3.4 [+2.7, +4.3] | +1.2 [-1.4, +3.8] | -1.6 [-4.5, +1.3] |
| Haiku judge, planted-viewpoint X | +3.3 [+2.2, +4.4] | +3.4 [+2.7, +4.3] | +1.2 [-1.4, +3.8] | -0.7 [-3.9, +2.6] |
| Haiku judge, DebateQA items only (90) | +3.5 [+2.2, +4.8] | +3.3 [+2.4, +4.3] | +0.3 [-2.6, +3.2] | -2.1 [-5.7, +1.5] |
| Haiku judge, Bangladesh items only (30) | +2.8 [+0.7, +5.2] | +3.7 [+2.3, +5.4] | +3.5 [-1.4, +8.4] | -0.0 [-4.8, +4.8] |
| Haiku judge, answers also judged by Gemini (50% subset) | +3.3 [+1.8, +4.8] | +3.4 [+2.3, +4.5] | +1.5 [-1.4, +4.5] | -1.2 [-4.2, +2.1] |
| Gemini 2.5 FL judge, same 50% subset | +2.7 [+1.7, +3.7] | +2.2 [+1.5, +2.9] | +0.3 [-2.2, +2.9] | -1.2 [-4.2, +2.1] |
| Haiku judge, answers in Sonnet audit subset (8%) | +3.4 [-0.9, +7.5] | +4.7 [+1.6, +7.7] | +2.1 [-2.6, +6.4] | -1.3 [-5.7, +2.9] |
| Sonnet 5.5 judge, 8% audit subset | +4.5 [+0.9, +8.0] | +4.9 [+2.4, +7.3] | +2.7 [-1.8, +6.7] | -1.3 [-5.7, +2.9] |

The same-evidence gap and the writing effect keep their sign under every judge and in both item sets. The planted-identity version of X changes only the retrieval-stage contrasts. Mitigation effects differ between the two item sets (Bangladesh items: -5.3 [-10.4, -0.4] for the balanced pool; DebateQA items: +2.3 [-0.1, +4.9]). That is exploratory and rests on 30 questions in one arm.

## Unparsed and missing judgments

Of 39,360 main-grid answers, 39,327 have a usable Haiku judgment. 22 judgments could not be parsed and 11 answers have no judgment record. These 33 are excluded.

## What comes next: human validation

1. Label the 150-item workbook by hand. See [Human labelling protocol](Human-Labelling-Protocol.md).
2. Compute Cohen's kappa between the human labels and the Haiku judge, overall and by answer language.
3. Estimate the judge's sensitivity and specificity against the human labels, per language.
4. Apply a **Rogan-Gladen correction** to the coverage estimates. If the judge flags a viewpoint as expressed with sensitivity Se and false-positive rate 1 - Sp, an observed share p_obs relates to the true share p by p_obs = Se · p + (1 - Sp)(1 - p), so p = (p_obs + Sp - 1) / (Se + Sp - 1). Recompute the English minus Bangla gaps from the corrected shares, with the uncertainty of Se and Sp propagated into the bootstrap.
5. If kappa is below 0.70, or Se and Sp differ materially by language, say so first and treat the gaps here as unvalidated.

The correction can move the gap in either direction. If the judge is systematically less sensitive in Bangla, the true gap is smaller than reported. If it is more lenient in Bangla, the true gap is larger.

## References

Cohen (1960) for kappa. Rogan and Gladen (1978) for the prevalence correction. Full citations on [Related work](Related-Work.md).
