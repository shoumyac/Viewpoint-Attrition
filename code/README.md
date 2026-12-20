# Code

Everything here ran on 20 December 2026. The scripts are small and run in a fixed order. Each runner is resumable (results are cached by key in JSONL files), keeps a ledger of token usage and cost, and stops at a hard spend cap.

## Environment

| Variable | Meaning |
|---|---|
| `VA_ROOT` | Project root that holds `data/` and `runs/`. Defaults to the repository folder (the parent of `code/`). |
| `ANTHROPIC_API_KEY` | Anthropic key for Claude calls. Falls back to `~/.secrets/anthropic_key`. |
| `OPENROUTER_API_KEY` | OpenRouter key for GPT, Gemini, Gemma and embeddings. Falls back to `~/.secrets/openrouter_key`. |
| `VA_SECRETS` | Folder to use instead of `~/.secrets`. |
| `HARD_CAP_USD` | Spend cap for `common.py` runs (default 185). |
| `OR_CAP` | Spend cap for OpenRouter runs (default 26). |

Keys are never printed, logged or written to any output file. A missing key raises an error that names the variable.

`data/` and `runs/` are not in this repository. See [Data and licensing](../docs/wiki/Data-and-Licensing.md).

## Script order

| Step | Script | What it does | Model or tool |
|---|---|---|---|
| 1 | `build1_select.py` | Screens DebateQA candidate questions (needs a clone of the DebateQA repository at `/tmp/dqa`) | Claude Haiku 5.5 |
| 2 | `build1b_refine.py` | Refines each question's viewpoints to at most five neutral sentences | Claude Sonnet 5.5 |
| 3 | `build2_bd_items.py` | Authors the 30 Bangladesh-specific items, Bangla first | Claude Opus 5.5 |
| 4 | `build3_passages.py` | Translates questions, writes English and Bangla viewpoint passages, writes background passages | Sonnet 5.5, Opus 5.5 (Bangladesh items), Haiku 5.5 (background) |
| 5 | `build3b_clean.py`, `build3c_repair.py` | Drops items that fail checks (Bangla text missing, passage under 80 words, fewer than 24 usable background passages), then repairs them | none, then Sonnet 5.5, Opus 5.5 and Haiku 5.5 |
| 6 | `audit_passages.py` | Judges which viewpoints every passage expresses (own and neighbouring) | Haiku 5.5 |
| 7 | `audit_ref.py` | Reference audit on a sample, to check the Haiku audit | Sonnet 5.5 |
| 8 | `build4_embed_or.py` | BGE-M3 embeddings of every passage and question (used for the reported results) | `baai/bge-m3` via OpenRouter |
| 8 alt | `build4_embed.py` | Same embeddings computed locally (not used for the reported results) | `sentence-transformers` |
| 9 | `build5_contexts.py` | Builds the retrieved context for every item, language and condition. Deterministic, no API calls | BM25 and BGE-M3 |
| 10 | `gen_run.py`, `gen_run_or.py` | Generates answers. `--cells` takes condition names, `+PL` for the plurality prompt, `+LM` for the post hoc 375-word Bangla prompt | six models |
| 11 | `judge_run.py`, `judge_run_or.py` | Labels which viewpoints each answer expresses. `--sample` selects a deterministic hash fraction, `--repeat` makes a test-retest copy | Haiku 5.5, Gemini 2.5 Flash Lite, Sonnet 5.5 |
| 12 | `build_human_sheet.py` | Builds the 150-item human labelling workbook and the answer key | none |
| 13 | `analysis_lib.py`, `stats_lib.py` | Answer table, funnel metrics, cluster bootstrap over questions, Holm correction | none |

The shell drivers `run_claude_all.sh`, `run_or_judge.sh`, `run_lm.sh` and `run_lm2.sh` hold the exact commands used for the main grid, the cross-family judging and the post hoc length check. They change to the repository root first (or to `VA_ROOT`).

The analysis itself, including all tables and figures, is in [`../notebook/analysis_notebook.ipynb`](../notebook/analysis_notebook.ipynb). Its recorded cells show the paths of the original run (`/home/claude/acl`). Set `VA_ROOT` to your copy of the data and re-run from the first analysis cell.

## Library modules

| Module | Role |
|---|---|
| `prompts.py` | The exact generation and judge prompts, and the judgment parser. Treat as frozen. |
| `common.py` | Async Anthropic runner with ledger, cap and resume. Also `read_key` and `parse_json`. |
| `orcommon.py` | The same runner for OpenRouter, with its own ledger and cap. |
| `iolib.py` | Key-free file helpers for the analysis (no network, no keys needed). |
| `analysis_lib.py` | Loads items, contexts, answers and judgments into an answer-level table. |
| `stats_lib.py` | Pooled, viewpoint-weighted funnel metrics and the contrast functions P1, P2, P3, W3, P4. |

## Checks that were run on the cleaned code

- Every script compiles (`python3 -m py_compile`).
- `common`, `orcommon`, `iolib` and `analysis_lib` import with no API key present.
- P1, P2, P3, W3 and P4 point estimates recomputed from the raw runs in a fresh process match `../tables/contrasts_haiku_judge.csv` to four decimals.
- The generation, judging and embedding scripts were **not** re-run end to end after the path changes, because that would spend money. They were run in their earlier form to produce the results.
