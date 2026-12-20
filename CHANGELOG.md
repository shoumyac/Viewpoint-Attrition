# Changelog

All notable changes to this repository are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

- Zenodo DOI added to the README badge, the BibTeX entry and `CITATION.cff`.
- Human labels on the 150-item workbook, judge-human kappa and the Rogan-Gladen corrected gaps, once the labels are in.

## [0.1.0] - 2026-12-20

First repository release of the study as run on 20 December 2026. Archived on Zenodo: DOI of this version 10.5281/zenodo.25443155, DOI for all versions 10.5281/zenodo.25443154.

### Added

- Study code in `code/`: item construction, passage generation and audit, retrieval contexts, generation and judging runners, analysis and statistics libraries, human-labelling workbook builder.
- `tables/` (11 CSV files) and `figures/` (3 PNG files) with every number in the report.
- `docs/REPORT.md` (full results), `docs/ANALYSIS_PLAN_AND_DEVIATIONS.md` (design as run, deviations, post hoc analyses) and `docs/wiki/` (page sources for the GitHub wiki).
- `scripts/publish_wiki.ps1` to copy `docs/wiki/` into the GitHub wiki.
- `README.md`, `LICENSE` (MIT), `CITATION.cff`, `CONTRIBUTING.md`, `.gitattributes`, `code/README.md`.
- `notebook/analysis_notebook.ipynb`, the recorded analysis notebook.

### Changed relative to the working copy that produced the results

- Code made path-portable: the project root defaults to the repository folder (override with `VA_ROOT`), scripts import from their own folder, shell drivers change to the repository root, and API keys are read from `ANTHROPIC_API_KEY` and `OPENROUTER_API_KEY` or from `~/.secrets/` (override the folder with `VA_SECRETS`). A missing key now raises a clear error.
- Code comments that said "pre-registered" now say "analysis plan". The prompts and models are unchanged.
- Notebook cleaned: the cells that wrote documentation files were removed and wording was corrected. Recorded outputs are kept, and hard-coded paths from the original run remain in the recorded cells.
- Report and analysis plan moved into `docs/`, with links and image paths updated. The analysis plan file was renamed from `PREREG_AND_DEVIATIONS.md`.
- Corrected the share of viewpoint passages that also voice a neighbouring viewpoint from "42 to 46 percent" to "44 to 47 percent" (English 212 of 450, Bangla 199 of 450).
- Corrected the number of background passages per question and language to 26 to 30 (mean 29.8) and the mean English viewpoint passage length to about 187 words.
- Stated judgment counts exactly: of 39,360 main-grid answers, 39,327 have a usable Haiku 5.5 judgment, 22 judgments could not be parsed and 11 answers have no judgment record. The 33 are excluded.

### Checked

- Point estimates of P1, P2, P3, W3 and P4 were recomputed from the raw runs with the patched code in a fresh process with no API key present. They match `tables/contrasts_haiku_judge.csv` to four decimals. No result changed.

### Not included, on purpose

- `data/` (items, passages, retrieval contexts) and `runs/` (model answers and judgments): the questions are adapted from DebateQA, whose licence is unconfirmed.
- API keys. None were stored in this repository.
