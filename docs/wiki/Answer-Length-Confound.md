# Answer length confound

**Status: post hoc.** This analysis was designed after the main results were seen. Treat it as an explanation to test, not as a pre-specified finding.

## What happened

Every prompt asks for "about 250 words". Under that same instruction, several models write **shorter answers in Bangla than in English**, and shorter answers cover fewer viewpoints. Looking at the main contrasts, the gap looked like it might be a length effect, so two checks followed.

## Check 1: a regression (mediation check, not causal)

Within the two matched-evidence conditions (OM and OC), an answer-level regression with question and model-by-condition fixed effects estimates the Bangla effect on coverage as answered, and again with log word count added. Length is itself influenced by language, so this is a mediation check, not a causal estimate.

| Scope | Answers | Bangla effect as answered (points) | Bangla effect at equal length (points) |
|---|---|---|---|
| Claude (3) | 2,877 | -5.74 (SE 0.55) | +0.81 (SE 1.07) |
| Cross-family (3) | 4,316 | -0.83 (SE 0.49) | -0.20 (SE 0.52) |
| All 6 | 7,193 | -2.80 (SE 0.41) | -0.42 (SE 0.50) |
| Haiku5.5 | 1,437 | -3.82 (SE 0.77) | -1.13 (SE 1.17) |
| Haiku4.5 | 960 | -9.38 (SE 1.11) | +1.03 (SE 4.24) |
| Sonnet5.5 | 480 | -4.17 (SE 1.10) | -0.75 (SE 3.08) |
| GPT5.6-Luna | 1,440 | -2.10 (SE 0.90) | -0.29 (SE 3.54) |
| Gemini2.5-FL | 1,438 | -0.29 (SE 0.88) | -2.87 (SE 1.14) |
| Gemma4-31B | 1,438 | -0.10 (SE 0.69) | +0.46 (SE 0.65) |

Once length is controlled, the Claude gap disappears. For the three non-Claude models there was little gap to explain.

## Check 2: ask for 375 Bangla words

All six models were re-run in Bangla only, on four conditions (OM, OC, MX-dense and NR), with the Bangla prompt asking for "about 375 words" instead of 250 (7,200 additional answers). The same judge labelled them.

| Model | English words | Bangla words (250 prompt) | Bangla words (375 prompt) | Gap at 250 words | Gap at 375 words |
|---|---|---|---|---|---|
| Haiku5.5 | 293 | 227 | 325 | +4.0 [+2.5, +5.5] | +1.4 [-0.2, +2.9] |
| Haiku4.5 | 259 | 148 | 216 | +9.6 [+7.5, +11.6] | +5.8 [+3.9, +7.7] |
| Sonnet5.5 | 279 | 209 | 324 | +4.3 [+2.4, +6.5] | -0.4 [-1.8, +0.9] |
| GPT5.6-Luna | 268 | 201 | 282 | +2.2 [+0.6, +3.9] | -0.8 [-2.5, +0.8] |
| Gemini2.5-FL | 248 | 300 | 411 | +0.2 [-1.5, +1.9] | -3.9 [-5.5, -2.2] |
| Gemma4-31B | 245 | 228 | 316 | +0.4 [-0.8, +1.7] | -2.4 [-3.5, -1.3] |
| All six |  |  |  | +3.4 [+2.7, +4.3] | -0.1 [-0.7, +0.6] |
| Claude (3) |  |  |  | +5.9 [+4.8, +7.1] | +2.2 [+1.3, +3.2] |
| GPT, Gemini, Gemma (3) |  |  |  | +0.9 [-0.0, +1.9] | -2.4 [-3.3, -1.4] |

- Pooled over six models, the writing gap goes from +3.4 [+2.7, +4.3] at 250 words to -0.1 [-0.7, +0.6] at 375 words.
- The 375-word target overshoots for Gemini and Gemma (Bangla then covers more than English) and undershoots for Haiku 4.5, whose Bangla stays about 17 percent shorter and whose gap stays at +5.8 [+3.9, +7.7].
- The target was not tuned per model.

![Length check](../../figures/fig3_length_check.png)

*Figure 3. a) Words per answer. b) English minus Bangla coverage gap with matched evidence, as answered and after controlling for log word count. c) The same gap when the Bangla prompt asks for about 375 words instead of 250.*

## Reading

1. **A fixed word budget is not neutral across languages.** The same instruction produces different amounts of text in Bangla and English. Part of what looks like viewpoint attrition is a verbosity difference.
2. **The headline effect depends on the model family and on the prompt's word budget.** It is large for the Claude models and small for the others, and it vanishes pooled when Bangla is given more words.
3. **Coverage follows length.** That does not by itself say the model drops viewpoints for lack of room. A short answer may simply have less space for a fourth viewpoint.
4. **A matched-length prompt would be the right primary design in a replication.** Matching words is not a perfect fix, because a Bangla word and an English word carry different amounts of content. Matching tokens or matching information content are alternatives.

## What is not established

- Whether Bangla answers are shorter because of the model's Bangla fluency, its tokenization, or its sense of what a word budget means.
- Whether the length effect would also appear in other language pairs. A Spanish and Swahili arm was discussed but not run.
- Whether the 375-word result survives human labels.
