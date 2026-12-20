# Documentation index

This folder holds the written record of the study. Start with the report, then read the analysis plan to see what was specified, what changed and what is post hoc.

| Document | What it is | Read it when |
|---|---|---|
| [REPORT.md](REPORT.md) | Full results: primary contrasts, retrieval stage, answer coverage, mitigations, length check, judge reliability, limits, spend | You want the numbers |
| [ANALYSIS_PLAN_AND_DEVIATIONS.md](ANALYSIS_PLAN_AND_DEVIATIONS.md) | Design as run, ten deviations, analyses that were not pre-specified, what was not done | You want to know how far to trust each claim |
| [wiki/Home.md](wiki/Home.md) | Wiki pages in plain language, one topic each | You want to understand or reproduce a part of the study |

## Wiki pages

| Topic | Page |
|---|---|
| Overview and navigation | [Home](wiki/Home.md) |
| Questions, viewpoints, passages, audit | [Study design](wiki/Study-Design.md) |
| The 11 evidence conditions and how contexts are built | [Evidence conditions](wiki/Evidence-Conditions.md) |
| IC, AC, R, L, the exact decomposition and the contrasts | [Metrics and decomposition](wiki/Metrics-and-Decomposition.md) |
| Models, sampling and the exact prompts | [Models and prompts](wiki/Models-and-Prompts.md) |
| Primary contrasts, per-model results, coverage by condition | [Results](wiki/Results.md) |
| Why a fixed word budget is not neutral across languages | [Answer length confound](wiki/Answer-Length-Confound.md) |
| The judge, agreement between judges, sensitivity | [Judging and validation](wiki/Judging-and-Validation.md) |
| The 150-item human labelling workbook | [Human labelling protocol](wiki/Human-Labelling-Protocol.md) |
| Environment, keys, costs, how to re-run | [Reproducing the analysis](wiki/Reproducing-the-Analysis.md) |
| What is and is not released, DebateQA terms | [Data and licensing](wiki/Data-and-Licensing.md) |
| Every deviation and every limit | [Limitations and deviations](wiki/Limitations-and-Deviations.md) |
| Neighbouring work | [Related work](wiki/Related-Work.md) |
| Planned next steps | [Roadmap](wiki/Roadmap.md) |
| Terms and abbreviations | [Glossary](wiki/Glossary.md) |
| Short answers | [FAQ](wiki/FAQ.md) |

## About the wiki sources

The pages in `wiki/` are the source of the GitHub wiki. GitHub wikis are available for public repositories on GitHub Free, and for private repositories only on paid plans. Until then the pages are readable here. When the wiki is enabled, run `scripts/publish_wiki.ps1` from the repository root. It copies the pages, fixes the link and image paths for the wiki, and pushes only if you pass `-Push`.
