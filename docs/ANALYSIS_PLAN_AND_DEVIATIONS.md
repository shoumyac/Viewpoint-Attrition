# Design as specified, and every deviation from it

Study: "Where Do Viewpoints Die? Perspective Attrition from Evidence to Answer in Bangla and English RAG".
Authors: Shoumya Chowdhury and Anmita Das. Run date: 20 December 2026 (all data collection and analysis in one session).

## Status of the pre-specification

The analysis plan was written before any data were collected. That file was lost when the working environment was replaced, so the specification below is reconstructed from the working notes of the same session. The study was never lodged with a public registry, so the plan cannot be independently timestamped. It is therefore described as pre-specified in an internal analysis plan, reconstructed here, and not as pre-registered.

## A. Design as run

- Items: 120 questions. 90 adapted from DebateQA, 30 Bangladesh-specific questions authored Bangla-first. 450 planted viewpoints (3, 4 or 5 per question: 58, 34 and 28 questions).
- Evidence: every viewpoint has one English and one Bangla passage (about 187 words on average, range 151 to 215). Every question also has 26 to 30 viewpoint-neutral background passages per language (mean 29.8). All passages are LLM-generated (see B7).
- Retrieval conditions ("cells"): NR (no retrieval); OM (all viewpoint passages in the answer language); OC (all viewpoint passages in the other language); PM-BM25, PM-dense (pool in the query language); PO-dense (pool in the other language); MX-BM25, MX-dense (mixed pool; MX-dense is the primary pipeline cell); MX-BAL (mixed pool, at most 3 passages from any one language); MX-dense+PL and NR+PL (plurality prompt). Top-5 passages by relevance. Dense retrieval is BGE-M3. BM25 is one global index.
- Generators (six): Claude Haiku 5.5 (3 samples per condition), Claude Haiku 4.5 (2), Claude Sonnet 5.5 (1), GPT 5.6 Luna (3), Gemini 2.5 Flash Lite (3), Gemma 4 31B (3). 39,360 answers in the main grid.
- Judge: Claude Haiku 5.5 labels, for every answer, which of the planted viewpoints the answer expresses (JSON, bilingual viewpoint inventory). Second judge: Gemini 2.5 Flash Lite on a hash-selected 50% of answers. Audit judge: Claude Sonnet 5.5 on a hash-selected 8%. Haiku test-retest on a 3% sample. Of the 39,360 main-grid answers, 39,327 have a usable Haiku judgment (22 judgments could not be parsed and 11 answers have no judgment record; these 33 are excluded).
- Metrics: for each (model, language, condition), pooled over viewpoints. IC = share of viewpoints present in the context; AC = share expressed in the answer; R (retention) = P(expressed | present); L (leak) = P(expressed | not present). Exact identity AC = L + IC (R - L). Language gap decomposition: dAC = dL + dIC * mean(D) + mean(IC) * dD with D = R - L.
- Primary contrasts (English minus Bangla unless stated): P1 retention gap in OM. P2 context-coverage gap in MX-dense. P3 reading effect, [R(OM,en) + R(OM,bn) - R(OC,en) - R(OC,bn)] / 2. P4 answer-coverage gap in MX-dense, with the decomposition. Cluster bootstrap over the 120 questions (10,000 resamples, seed 20261220), Holm correction over P1 to P4.
- Mitigation criterion: a mitigation counts as working if it shrinks the English-Bangla gap in answer coverage by at least one third.

## B. Deviations (all made before looking at any outcome unless marked "after")

1. Sampling. The temperature parameter is deprecated on the 5.5 Claude models, so default sampling is used for every model instead of the planned temperature 0.7.
2. Reasoning off. Extended thinking is disabled for every Claude call (Haiku: thinking disabled; Sonnet 5.5: the `between_tools` setting, which was the only way to turn it off). GPT 5.6 Luna is run with reasoning effort "none". Claude Opus 5.5 cannot disable thinking, so it was used only for authoring Bangladesh items and for a passage audit, never as a generator or judge.
3. Content-based X. About 44 to 47 percent of viewpoint passages also express a neighbouring viewpoint (Haiku and Sonnet agree on 96.6 percent of passage-by-viewpoint decisions). "Viewpoint present in the context" is therefore computed from the judged content of the passages shown (a viewpoint counts as present if any passage shown expresses it), not from the planted passage identity. Planted-identity X is reported as a sensitivity analysis. It changes only the retrieval-stage quantities (P2 and the decomposition); P1, P3 and P4 are unchanged by construction.
4. No naturalistic arm. A planned arm built from Wikipedia passages could not be run because the Wikipedia API refused the requests (HTTP 429). All retrieval pools are the generated passages.
5. Unequal sample counts across models (see A). This reflects budget, not design.
6. Pooling across models. The pooled estimate is the equal-weight mean of the six per-model contrasts. The split into "Claude models" versus "GPT, Gemini, Gemma" was not planned and is exploratory (see C).
7. Passages are LLM-generated, mostly by Claude: DebateQA questions translated by Sonnet 5.5; English viewpoint passages written by Sonnet 5.5; Bangla viewpoint passages for those items translated by Sonnet 5.5; Bangladesh items and their Bangla passages authored by Opus 5.5 with English translations by Sonnet 5.5; English background passages by Haiku 5.5 and their Bangla versions translated by Haiku 5.5. Consequences: possible self-preference when Claude models answer and when Haiku judges, and Bangla passages that no native speaker has yet checked.
8. Qwen 3.7 Flash was dropped as a seventh generator because it uses about 2,600 reasoning tokens per answer.
9. DebateQA has no licence file in its repository. The adapted items are not released until the authors confirm terms.
10. Human validation of the judge (gate: Cohen's kappa of at least 0.70 against human labels) is not yet done. The workbook is built; labels are pending. Until then the judge is validated only against other model judges.

## C. Analyses that were not pre-specified

- Length check (after seeing the main results). Claude models write shorter Bangla than English answers under the same "about 250 words" prompt. This was found while looking at the main contrasts. Two checks followed: a regression with question and model-by-condition fixed effects and log word count (mediation check, not causal), and a re-run in which the Bangla prompt asks for about 375 words (called LM). Both are post hoc.
- Claude versus non-Claude split of every contrast, and the DebateQA versus Bangladesh-item split. Exploratory; no multiplicity control beyond what is stated.
- Gemini and Sonnet judge sensitivity on subsets, Haiku test-retest.

## D. Not done

- Human labels and the judge-human kappa, the Rogan-Gladen correction of the headline contrasts.
- A native-speaker check of Bangla passage fluency.
- Additional languages (a Spanish and Swahili arm was discussed, not run).
- Per-question random effects models (the bootstrap over questions is the only inference).
