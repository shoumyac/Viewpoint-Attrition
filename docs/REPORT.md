# Where do viewpoints die? Results of the full run

> Draft analysis, not peer reviewed. No human labels yet: every number is conditional on a model judge.

Shoumya Chowdhury and Anmita Das. Run on 20 December 2026. Every number below was computed by the code in [`../code/`](../code/) and is stored in [`../tables/`](../tables/). Intervals are 95 percent percentile intervals from a cluster bootstrap over the 120 questions (10,000 resamples, seed 20261220). Gaps are English minus Bangla, in percentage points of viewpoint coverage, so a positive number means English answers keep more viewpoints.

## 1. What was found, in six lines

1. With the same evidence given in both languages, English answers keep more of the viewpoints than Bangla answers: +3.3 [+2.2, +4.4] points pooled over six models (Holm-adjusted p <0.001). The pooled number hides large differences: Claude models +5.6 [+4.2, +7.0], GPT, Gemini and Gemma +1.1 [-0.2, +2.4].
2. The gap is created when the answer is written, not when evidence is retrieved or read. Switching the language of the evidence changes nothing (reading effect +0.2 [-0.4, +0.8]), while switching the language of the answer does (writing effect +3.4 [+2.7, +4.3]).
3. Retrieval is not where Bangla loses. Dense retrieval returns slightly more of the planted viewpoints for Bangla questions than for English ones (-1.6 [-4.5, +1.3] points, not significant), and neither the language-balanced pool nor the plurality prompt narrows the final gap.
4. Most of the writing gap is answer length. Claude models write shorter Bangla than English answers under the same "about 250 words" instruction. Controlling for length removes the Claude gap, and asking for about 375 Bangla words removes the pooled six-model gap (+3.4 [+2.7, +4.3] at 250 words, -0.1 [-0.7, +0.6] at 375). This check was run after seeing the main results.
5. Retrieval raises answer coverage a lot in both languages, a little more in Bangla: +26.7 [+23.2, +30.2] points for English questions and +29.6 [+26.3, +32.9] for Bangla. The language gap in the full pipeline (+1.2 [-1.4, +3.8]) is not distinguishable from zero.
6. The judge has not yet been checked against humans. Model judges agree well (Haiku against Sonnet kappa 0.75, Haiku test-retest kappa 0.92), but the human kappa of 0.70 that the plan set as a gate is still to be measured.

## 2. Design in brief

120 questions (90 adapted from DebateQA, 30 Bangladesh-specific questions written Bangla-first) with 450 planted viewpoints. Each viewpoint has an English and a Bangla passage; each question has about 30 viewpoint-neutral background passages per language. Six models answered every question in both languages under 11 evidence conditions: no retrieval, all viewpoint passages in the answer language or in the other language, and top-5 retrieval (BM25 or BGE-M3 dense) from a same-language, other-language or mixed pool, plus a language-balanced mixed pool and a plurality prompt. That is 39,360 answers. 39,327 have a usable Haiku 5.5 judgment; 22 judgments could not be parsed and 11 answers have no judgment record (all 33 are left out). Full specification and every deviation are in [ANALYSIS_PLAN_AND_DEVIATIONS.md](ANALYSIS_PLAN_AND_DEVIATIONS.md).

Coverage notation: IC is the share of viewpoints present in the context, AC the share expressed in the answer, R (retention) the share expressed when present, L (leak) the share expressed when absent. AC = L + IC (R - L) holds exactly. Presence in the context is judged from passage content, because 44 to 47 percent of viewpoint passages also voice a neighbouring viewpoint.

## 3. Primary contrasts

| Contrast | All six models (equal weight) | Claude models (3) | GPT, Gemini, Gemma (3) | Holm p (all six) |
|---|---|---|---|---|
| P1 retention gap, same evidence (OM) | +3.3 [+2.2, +4.4] | +5.6 [+4.2, +7.0] | +1.1 [-0.2, +2.4] | <0.001 |
| P2 context-coverage gap, MX-dense | -1.6 [-4.5, +1.3] | -1.6 [-4.5, +1.3] | -1.6 [-4.5, +1.3] | 0.818 |
| P3 reading effect | +0.2 [-0.4, +0.8] | -0.2 [-1.1, +0.6] | +0.7 [-0.1, +1.4] | 0.818 |
| P4 answer-coverage gap, MX-dense | +1.2 [-1.4, +3.8] | +3.3 [+0.6, +5.9] | -0.9 [-3.7, +1.8] | 0.818 |
| Writing effect W3 (not in Holm family) | +3.4 [+2.7, +4.3] | +5.9 [+4.8, +7.1] | +0.9 [-0.0, +1.9] | n/a |
| Decomposition of P4: leak part | -3.4 [-10.8, +4.2] | -2.8 [-12.2, +7.2] | -4.1 [-11.6, +3.1] | n/a |
| Decomposition of P4: coverage part | -1.2 [-3.5, +1.0] | -1.2 [-3.5, +1.0] | -1.2 [-3.5, +1.0] | n/a |
| Decomposition of P4: discrimination part | +5.8 [-1.2, +12.7] | +7.3 [-2.0, +16.0] | +4.3 [-2.4, +11.4] | n/a |
| No-retrieval gap (parametric knowledge) | +4.0 [+2.4, +5.7] | +6.1 [+3.9, +8.3] | +1.9 [+0.0, +3.9] | n/a |

Context coverage does not depend on the answering model, so the P2 row and the coverage part repeat in every column. Holm correction covers P1 to P4 on the pooled estimate. The Claude and non-Claude split was not planned and has no multiplicity control; read it as a description of where the pooled effect comes from. The decomposition parts are imprecise because only 7 to 9 percent of viewpoints are absent from the context, so the leak rate rests on few observations.

![Language gap by model](../figures/fig1_language_gap_forest.png)

Figure 1. English minus Bangla viewpoint coverage in points, per model and pooled. Panel a: same evidence in both languages. Panel b: full retrieval pipeline (mixed pool, dense retrieval). Bars are 95 percent bootstrap intervals over 120 questions. Judge: Haiku 5.5.

### Per model

| Model | P1 same-evidence gap | W3 writing effect | P4 pipeline gap | No-retrieval gap |
|---|---|---|---|---|
| Haiku5.5 | +4.5 [+2.3, +6.8] | +4.0 [+2.5, +5.5] | +3.2 [+0.5, +6.1] | +2.7 [-0.1, +5.4] |
| Haiku4.5 | +9.1 [+6.7, +11.6] | +9.6 [+7.5, +11.6] | +6.6 [+3.1, +9.8] | +13.7 [+10.3, +17.2] |
| Sonnet5.5 | +3.1 [+0.9, +5.5] | +4.3 [+2.4, +6.5] | +0.0 [-3.5, +3.4] | +1.9 [-2.1, +6.0] |
| GPT5.6-Luna | +2.9 [+0.5, +5.2] | +2.2 [+0.6, +3.9] | -0.1 [-3.4, +3.3] | +0.9 [-1.8, +3.6] |
| Gemini2.5-FL | +0.1 [-1.7, +2.0] | +0.2 [-1.5, +1.9] | -2.4 [-5.7, +1.1] | +2.2 [-0.8, +5.2] |
| Gemma4-31B | +0.2 [-1.5, +2.0] | +0.4 [-0.8, +1.7] | -0.4 [-3.4, +2.8] | +2.7 [-0.1, +5.5] |

Haiku 4.5, the oldest model, drives most of the Claude effect, and it also has the largest gap when nothing is retrieved, so part of that gap is what the model knows in Bangla rather than what it does with evidence.

## 4. Retrieval stage

| Condition | Context coverage, English question | Context coverage, Bangla question | English share of passages (en / bn question) |
|---|---|---|---|
| All viewpoints, same language | 100.0 | 100.0 | 100% / 0% |
| All viewpoints, other language | 100.0 | 100.0 | 0% / 100% |
| BM25, same-language pool | 87.8 | 86.2 | 100% / 0% |
| Dense, same-language pool | 96.2 | 96.7 | 100% / 0% |
| Dense, other-language pool | 96.0 | 94.9 | 0% / 100% |
| BM25, mixed pool | 87.8 | 86.2 | 100% / 0% |
| Dense, mixed pool (primary) | 91.3 | 92.9 | 77% / 24% |
| Dense, mixed, max 3 per language | 85.3 | 85.3 | 59% / 41% |

Dense retrieval treats the two languages alike here, although each question mostly retrieves passages in its own language (English questions get 77 percent English passages, Bangla questions 24 percent): the context-coverage gap is -1.6 [-4.5, +1.3] points in the mixed pool, and the interval includes zero. Three details matter. First, BM25 cannot cross languages, so its mixed-pool condition collapses to the same-language one (English questions get 100 percent English passages, Bangla questions 0 percent). Second, dense retrieval beats BM25 in the mixed pool: English coverage difference +3.6 [0.0, 7.4], Bangla +6.7 [+3.3, +10.2] points (`../tables/dense_vs_bm25_mixed_pool.csv`). Third, the mixed pool covers fewer viewpoints (91.3 and 92.9 percent) than a dense same-language pool (96.2 and 96.7 percent), most likely because English and Bangla copies of one viewpoint compete for the same five slots; capping at three passages per language lowers context coverage further, to 85.3 percent in both languages.

## 5. Answer coverage by condition

| Condition | Answer coverage, English question | Answer coverage, Bangla question |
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

![Coverage by condition](../figures/fig2_coverage_by_condition.png)

Figure 2. Share of planted viewpoints present in the retrieved context (a) and expressed in the final answer (b), per condition and question language, pooled over six models. Bars are 95 percent bootstrap intervals over 120 questions.

Answer coverage without retrieval is already 59.0 percent (English) and 55.0 percent (Bangla), which is the knowledge the models bring themselves. Retrieval of the full viewpoint set lifts it to 92.3 and 89.0 percent.

### Mitigations

The language-balanced pool changes the pooled gap by +0.3 [-2.1, +2.7] points and the plurality prompt by +0.9 [-0.2, +2.1] (both relative to the dense mixed pool, intervals include zero). The plan's criterion was a shrinkage of at least one third. It is not met, and the baseline pipeline gap itself (+1.2 [-1.4, +3.8]) is too small to shrink meaningfully. Retrieval did narrow the gap relative to answering from memory: the gap in the pipeline condition minus the gap with no retrieval is -2.9 [-5.7, +0.1] points (p = 0.054, exploratory).

## 6. Answer length

Under the same word budget, Bangla answers are shorter than English ones for five of the six models (Gemini writes longer Bangla). Within the two matched-evidence conditions:

| Scope | Bangla effect as answered (points) | Bangla effect at equal length (points) |
|---|---|---|
| Claude (3) | -5.74 (SE 0.55) | +0.81 (SE 1.07) |
| Cross-family (3) | -0.83 (SE 0.49) | -0.20 (SE 0.52) |
| All 6 | -2.80 (SE 0.41) | -0.42 (SE 0.50) |

![Length check](../figures/fig3_length_check.png)

Figure 3. a) Words per answer. b) English minus Bangla coverage gap with matched evidence, as answered and after controlling for log word count (a mediation check, since length is itself influenced by language). c) The same gap when the Bangla prompt asks for about 375 words instead of 250.

Post hoc length-matched re-run (all six models, Bangla only, four conditions, same judge):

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

The 375-word prompt overshoots for Gemini and Gemma (Bangla then covers more than English) and undershoots for Haiku 4.5 (Bangla stays about 17 percent shorter and the gap stays at +5.8 [+3.9, +7.7]). Coverage follows length. The honest reading is that a fixed word budget is not neutral across languages, and the pre-specified prompt turned a verbosity difference into an apparent viewpoint gap. A matched-length prompt would be the right primary design in a replication.

## 7. Judge reliability and sensitivity

| pair | answers | decisions | agree | kappa |
|---|---|---|---|---|
| haiku vs gemini | 19581 | 73313 | 90.6% | 0.654 |
| haiku vs sonnet | 3146 | 11795 | 92.2% | 0.746 |
| gemini vs sonnet | 3146 | 11796 | 92.7% | 0.721 |
| haiku vs haiku_retest | 1158 | 4348 | 97.5% | 0.92 |

Gemini is the most lenient judge (87.6 percent of decisions positive against 80.4 percent for Haiku); all three judges rate Bangla answers slightly lower than English ones, which is what a real gap would produce but also what a judge that is weaker in Bangla would produce. Only the human labels can separate the two.

| Analysis | P1 retention gap OM | W3 writing effect | P4 AC gap MX-dense | P2 coverage gap MX-dense |
|---|---|---|---|---|
| PRIMARY: Haiku judge, judged X, all answers | +3.3 [+2.2, +4.4] | +3.4 [+2.7, +4.3] | +1.2 [-1.4, +3.8] | -1.6 [-4.5, +1.3] |
| Haiku judge, planted-viewpoint X | +3.3 [+2.2, +4.4] | +3.4 [+2.7, +4.3] | +1.2 [-1.4, +3.8] | -0.7 [-3.9, +2.6] |
| Haiku judge, DebateQA items only (90) | +3.5 [+2.2, +4.8] | +3.3 [+2.4, +4.3] | +0.3 [-2.6, +3.2] | -2.1 [-5.7, +1.5] |
| Haiku judge, Bangladesh items only (30) | +2.8 [+0.7, +5.2] | +3.7 [+2.3, +5.4] | +3.5 [-1.4, +8.4] | -0.0 [-4.8, +4.8] |
| Haiku judge, answers also judged by Gemini (50% subset) | +3.3 [+1.8, +4.8] | +3.4 [+2.3, +4.5] | +1.5 [-1.4, +4.5] | -1.2 [-4.2, +2.1] |
| Gemini 2.5 FL judge, same 50% subset | +2.7 [+1.7, +3.7] | +2.2 [+1.5, +2.9] | +0.3 [-2.2, +2.9] | -1.2 [-4.2, +2.1] |
| Haiku judge, answers in Sonnet audit subset (8%) | +3.4 [-0.9, +7.5] | +4.7 [+1.6, +7.7] | +2.1 [-2.6, +6.4] | -1.3 [-5.7, +2.9] |
| Sonnet 5.5 judge, 8% audit subset | +4.5 [+0.9, +8.0] | +4.9 [+2.4, +7.3] | +2.7 [-1.8, +6.7] | -1.3 [-5.7, +2.9] |

The same-evidence gap and the writing effect keep their sign under every judge and in both item sets. The planted-identity version of X changes only the retrieval-stage contrasts (P2: -0.7 [-3.9, +2.6]). Mitigation effects differ between item sets (Bangladesh items: -5.3 [-10.4, -0.4] for the balanced pool; DebateQA items: +2.3 [-0.1, +4.9]). That is exploratory and rests on 30 questions in one arm.

## 8. Limits that matter

- No human labels yet. The judge is validated only against other model judges. The 150-item labelling workbook is built and the labels are pending (see [Human labelling protocol](wiki/Human-Labelling-Protocol.md)).
- All passages are LLM-generated, mostly by Claude; Bangla passages have not been read by a native speaker. Claude models may answer Claude-written passages more fluently, and Haiku judges Haiku answers.
- 120 questions. The bootstrap treats questions as the unit; model differences smaller than about 3 points cannot be resolved for one model.
- The retrieval stage is near ceiling in this controlled arm (91 to 97 percent context coverage), so there is little room for retrieval to lose viewpoints. The naturalistic arm that would test this could not be built.
- Default sampling and one sample for Sonnet 5.5, two for Haiku 4.5.
- The length experiment is post hoc, and the 375-word target was not tuned per model.
- DebateQA licence unconfirmed, so the adapted items are not published in this repository.

## 9. Spend

Anthropic key: $166.29 of the $200 on the key (hard cap in the code was $185). Claude Haiku 5.5 $30.16 (69,648 calls), Claude Sonnet 5.5 $89.03 (8,587), Claude Haiku 4.5 $39.87 (6,240), Claude Opus 5.5 $7.23 (178; item authoring and passage audit). OpenRouter key: $14.92 of $30. GPT 5.6 Luna $6.94, Gemini 2.5 Flash Lite $5.56 (generation and second judging), Gemma 4 31B $2.42, plus BGE-M3 embeddings (about 1.5 cents).

## 10. Files

In [`../tables/`](../tables/): `contrasts_haiku_judge.csv` (all primary contrasts, per model and pooled), `robustness_contrasts.csv`, `gap_by_cell.csv`, `retrieval_stage.csv`, `coverage_by_cell_language.csv`, `metrics_by_generator_cell_language.csv` (IC, AC, R, L for every model, language and condition), `judge_agreement.csv`, `length_control_OM_OC.csv`, `length_matched_check.csv`, `length_matched_words.csv`. Figures are in [`../figures/`](../figures/) and the code in [`../code/`](../code/).
