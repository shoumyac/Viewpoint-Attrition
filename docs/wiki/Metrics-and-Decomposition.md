# Metrics and decomposition

## The funnel

For a question with K planted viewpoints, each viewpoint v has two binary labels in each answer:

- **X(v)** = 1 if v is present in the retrieved context (judged from the content of the passages shown).
- **Y(v)** = 1 if the answer expresses v (judged by the model judge).

Pool these over viewpoints, questions and samples within one (model, answer language, condition) cell:

| Symbol | Name | Definition |
|---|---|---|
| IC | context coverage | share of viewpoints present in the context: sum X / sum K |
| AC | answer coverage | share expressed in the answer: sum Y / sum K |
| R | retention | P(expressed given present): sum XY / sum X |
| L | leak | P(expressed given absent): sum (1 - X)Y / sum (1 - X) |
| D | discrimination | R - L |

Everything is **viewpoint-weighted**: a question with five viewpoints counts for more than a question with three.

## The exact identity

```text
AC = L + IC (R - L)
```

This holds exactly, not approximately, because AC is a weighted average of the viewpoints that are present (retained at rate R) and absent (leaked at rate L). It is the reason the study plants viewpoints: the two rates can be read off separately, and a viewpoint that the model voices without having seen it (a leak) is not mistaken for retrieval success.

## Decomposing the language gap

For English (en) and Bangla (bn), write each gap as a difference, ΔAC = AC_en - AC_bn, and use D̄ and ĪC for the mean of the two languages. Then, exactly:

```text
ΔAC = ΔL + ΔIC · D̄ + ĪC · ΔD
```

| Part | Reads as |
|---|---|
| ΔL | the languages differ in how often a viewpoint is voiced without being in the context (the model's own knowledge) |
| ΔIC · D̄ | retrieval puts different shares of viewpoints in the English and Bangla contexts |
| ĪC · ΔD | given the same context quality, the model separates present from absent viewpoints differently |

Only 7 to 9 percent of viewpoints are absent from the primary context, so L rests on few observations and the leak and discrimination parts are imprecise. See [Results](Results.md).

## The contrasts

All are English minus Bangla, averaged equally over the six models unless a single model or family is named.

| Name | Definition |
|---|---|
| **P1** retention gap | R(OM, en) - R(OM, bn). In OM every viewpoint is present, so R is answer coverage. |
| **P2** context-coverage gap | IC(MX-dense, en) - IC(MX-dense, bn) |
| **P3** reading effect | ½ [R(OM, en) + R(OM, bn) - R(OC, en) - R(OC, bn)]. Own-language evidence minus other-language evidence. |
| **W3** writing effect | ½ [(R(OM, en) - R(OC, bn)) + (R(OC, en) - R(OM, bn))]. An English answer minus a Bangla answer, with the language of the evidence held fixed. Not in the Holm family. |
| **P4** answer-coverage gap | AC(MX-dense, en) - AC(MX-dense, bn), with the decomposition above |
| No-retrieval gap | AC(NR, en) - AC(NR, bn). What the models know without evidence. |
| RAG rise | AC(MX-dense, L) - AC(NR, L), per language |
| Gap change | (gap in a condition) - (gap in MX-dense). Positive means the gap grew. |

In P1 both the language of the evidence and the language of the answer differ between English and Bangla. W3 holds the evidence language fixed, so it isolates the answer language. P3 asks whether evidence in the answer language beats evidence in the other language.

## Inference

- **Cluster bootstrap over the 120 questions.** Each resample draws 120 questions with replacement and recomputes every pooled quantity. 10,000 resamples, seed 20261220. Intervals are 95 percentile intervals.
- **P-values.** Two-sided bootstrap p: twice the smaller tail share of the resampled estimates, with a plus-one correction. With 10,000 resamples the smallest reportable p is about 0.0002.
- **Multiplicity.** Holm correction over P1 to P4 on the pooled estimate. Every other contrast is descriptive. The Claude versus non-Claude split and the item-origin split were not planned.
- **Pooling across models.** The pooled estimate is the equal-weight mean of the six per-model contrasts. Sample counts differ across models (3, 2 or 1 per condition), and each model's estimate pools its own samples.

## Sensitivity analyses

| Variant | What changes |
|---|---|
| Planted-identity X | "Present" means the planted passage was shown, not that any passage expressed it. Changes only P2 and the decomposition. |
| Gemini or Sonnet judge | Same contrasts on the answers those judges also labelled |
| DebateQA or Bangladesh items only | 90 or 30 questions |

Results are in [Results](Results.md) and [Judging and validation](Judging-and-Validation.md). The code is `code/stats_lib.py` and `code/analysis_lib.py`.
