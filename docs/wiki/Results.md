# Results

Gaps are **English minus Bangla**, in percentage points of viewpoint coverage. A positive number means English answers keep more viewpoints. Intervals are 95% percentile intervals from a cluster bootstrap over the 120 questions. Judge: Claude Haiku 5.5. The full report with every table is [docs/REPORT.md](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/docs/REPORT.md).

> **Read this first.** There are no human labels yet. These numbers are conditional on a model judge. The length experiment is post hoc.

## 1. Primary contrasts

| Contrast | All six models (equal weight) | Claude models (3) | GPT, Gemini, Gemma (3) | Holm p (all six) |
|---|---|---|---|---|
| P1 retention gap, same evidence (OM) | +3.3 [+2.2, +4.4] | +5.6 [+4.2, +7.0] | +1.1 [-0.2, +2.4] | <0.001 |
| P2 context-coverage gap, MX-dense | -1.6 [-4.5, +1.3] | -1.6 [-4.5, +1.3] | -1.6 [-4.5, +1.3] | 0.818 |
| P3 reading effect | +0.2 [-0.4, +0.8] | -0.2 [-1.1, +0.6] | +0.7 [-0.1, +1.4] | 0.818 |
| P4 answer-coverage gap, MX-dense | +1.2 [-1.4, +3.8] | +3.3 [+0.6, +5.9] | -0.9 [-3.7, +1.8] | 0.818 |
| Writing effect W3 (post hoc, not in Holm family) | +3.4 [+2.7, +4.3] | +5.9 [+4.8, +7.1] | +0.9 [-0.0, +1.9] | n/a |
| Decomposition of P4: leak part | -3.4 [-10.8, +4.2] | -2.8 [-12.2, +7.2] | -4.1 [-11.6, +3.1] | n/a |
| Decomposition of P4: coverage part | -1.2 [-3.5, +1.0] | -1.2 [-3.5, +1.0] | -1.2 [-3.5, +1.0] | n/a |
| Decomposition of P4: discrimination part | +5.8 [-1.2, +12.7] | +7.3 [-2.0, +16.0] | +4.3 [-2.4, +11.4] | n/a |
| No-retrieval gap (parametric knowledge) | +4.0 [+2.4, +5.7] | +6.1 [+3.9, +8.3] | +1.9 [+0.0, +3.9] | n/a |

Holm correction covers P1 to P4 on the pooled estimate. The Claude versus non-Claude split was not planned and has no multiplicity control, so read it as a description of where the pooled effect comes from. Context coverage does not depend on the answering model, so the P2 row repeats in every column.

![English minus Bangla viewpoint coverage per model and pooled](../../figures/fig1_language_gap_forest.png)

*Figure 1. English minus Bangla viewpoint coverage in points, per model and pooled. Panel a: same evidence in both languages. Panel b: full retrieval pipeline (mixed pool, dense retrieval). Bars are 95 percent bootstrap intervals over 120 questions.*

### What this says

1. **With the same evidence, English keeps more viewpoints.** P1 is +3.3 [+2.2, +4.4], and it stays positive under every judge and in both item sets.
2. **The gap is made at writing.** Switching the language of the evidence changes nothing (P3 +0.2 [-0.4, +0.8]), while switching the language of the answer does (W3 +3.4 [+2.7, +4.3]).
3. **Retrieval is not where Bangla loses.** The context-coverage gap is -1.6 [-4.5, +1.3], so dense retrieval returns slightly more of the planted viewpoints for Bangla questions, though the interval includes zero.
4. **The full pipeline gap is small.** P4 is +1.2 [-1.4, +3.8], not distinguishable from zero pooled. It is +3.3 [+0.6, +5.9] for the Claude models and -0.9 [-3.7, +1.8] for GPT, Gemini and Gemma.

## 2. By model

| Model | P1 same-evidence gap | W3 writing effect | P4 pipeline gap | No-retrieval gap |
|---|---|---|---|---|
| Haiku5.5 | +4.5 [+2.3, +6.8] | +4.0 [+2.5, +5.5] | +3.2 [+0.5, +6.1] | +2.7 [-0.1, +5.4] |
| Haiku4.5 | +9.1 [+6.7, +11.6] | +9.6 [+7.5, +11.6] | +6.6 [+3.1, +9.8] | +13.7 [+10.3, +17.2] |
| Sonnet5.5 | +3.1 [+0.9, +5.5] | +4.3 [+2.4, +6.5] | +0.0 [-3.5, +3.4] | +1.9 [-2.1, +6.0] |
| GPT5.6-Luna | +2.9 [+0.5, +5.2] | +2.2 [+0.6, +3.9] | -0.1 [-3.4, +3.3] | +0.9 [-1.8, +3.6] |
| Gemini2.5-FL | +0.1 [-1.7, +2.0] | +0.2 [-1.5, +1.9] | -2.4 [-5.7, +1.1] | +2.2 [-0.8, +5.2] |
| Gemma4-31B | +0.2 [-1.5, +2.0] | +0.4 [-0.8, +1.7] | -0.4 [-3.4, +2.8] | +2.7 [-0.1, +5.5] |

Claude Haiku 4.5, the oldest model, drives most of the Claude effect, and it also has the largest gap when nothing is retrieved. Part of its gap is therefore what the model knows in Bangla rather than what it does with evidence.

## 3. Where the gap goes in the pipeline

The exact decomposition of the P4 gap (see [Metrics and decomposition](Metrics-and-Decomposition.md)):

| Part | Pooled estimate |
|---|---|
| Leak, ΔL | -3.4 [-10.8, +4.2] |
| Coverage, ΔIC · D̄ | -1.2 [-3.5, +1.0] |
| Discrimination, ĪC · ΔD | +5.8 [-1.2, +12.7] |

All three intervals include zero. Only 7 to 9 percent of viewpoints are absent from the primary context, so the leak rate rests on few observations.

## 4. Coverage by condition

Share of planted viewpoints expressed in the answer (AC), pooled over six models.

| Condition | English question | Bangla question |
|---|---|---|
| No retrieval | 59.0 | 55.0 |
| All viewpoints, same language | 92.3 | 89.0 |
| All viewpoints, other language | 92.2 | 88.7 |
| BM25, same-language pool | 82.4 | 80.6 |
| Dense, same-language pool | 88.9 | 86.8 |
| Dense, other-language pool | 89.1 | 85.2 |
| Dense, mixed pool (primary) | 85.7 | 84.6 |
| Dense, mixed, max 3 per language | 79.8 | 78.4 |
| Dense, mixed, plurality prompt | 86.7 | 84.6 |

![Coverage by condition](../../figures/fig2_coverage_by_condition.png)

*Figure 2. Share of planted viewpoints present in the retrieved context (a) and expressed in the final answer (b), per condition and question language, pooled over six models.*

- Without retrieval the models already express 59.0 percent of the viewpoints in English and 55.0 percent in Bangla. That is the knowledge they bring themselves.
- Handing over every viewpoint passage lifts this to 92.3 and 89.0 percent.
- Retrieval raises answer coverage in both languages, a little more in Bangla: +26.7 [+23.2, +30.2] points for English questions and +29.6 [+26.3, +32.9] for Bangla.
- Retrieval narrowed the language gap relative to answering from memory: the gap in the pipeline condition minus the no-retrieval gap is -2.9 [-5.7, +0.1] points (p = 0.054, exploratory).

## 5. Mitigations

| Mitigation | Change in the pooled gap (positive means the gap grew) |
|---|---|
| Language-balanced mixed pool (MX-BAL) | +0.3 [-2.1, +2.7] |
| Plurality prompt (MX-dense+PL) | +0.9 [-0.2, +2.1] |

The plan's criterion was a shrinkage of at least one third. It is **not met**, and the baseline pipeline gap itself is too small to shrink meaningfully.

## 6. What did not change

- The same-evidence gap and the writing effect keep their sign under the Haiku, Gemini and Sonnet judges and in both item sets.
- Planted-identity X changes only the retrieval-stage contrasts.
- Dense retrieval covers more viewpoints than BM25 in the mixed pool, because BM25 cannot cross languages: English questions +3.6 [+0.0, +7.4] points, Bangla questions +6.7 [+3.3, +10.2] points of context coverage.

Next: [Answer length confound](Answer-Length-Confound.md).
