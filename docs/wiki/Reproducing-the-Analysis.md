# Reproducing the analysis

## What you need

| Item | Where it comes from |
|---|---|
| This repository | GitHub |
| `data/` and `runs/` | The authors' private archive. **Not in this repository.** See [Data and licensing](Data-and-Licensing.md). |
| Python 3 with the packages in `requirements.txt` | `pip install -r requirements.txt` |
| API keys | Only if you regenerate or re-judge answers |

The recorded run used Python 3.13, numpy 2.5, pandas 3.0 and matplotlib 3.11.

## Expected folder layout

```text
<VA_ROOT>/
├── code/                     this repository's code/
├── data/
│   ├── items.json            120 items, viewpoints, passages, background passages
│   ├── contexts.json         retrieved context and X labels for every item, language and condition
│   ├── emb_index.json, doc_emb.npy, q_emb.npy     BGE-M3 embeddings
│   └── bg_flagged.json       background passages excluded from pools
└── runs/
    ├── gen_*.jsonl           every generated answer
    ├── judge_*.jsonl         every judgment
    ├── audit_passages.jsonl  the passage audit
    └── ledger*.jsonl         spend ledgers
```

By default `VA_ROOT` is the repository folder. To point at data elsewhere, set the variable before starting Python.

```bash
export VA_ROOT=/path/to/your/copy
```

On Windows PowerShell:

```powershell
$env:VA_ROOT = "C:\path\to\your\copy"
```

## Re-running the analysis (no cost)

1. Place `data/` and `runs/` under `VA_ROOT`.
2. Open `notebook/analysis_notebook.ipynb`. The recorded cells show the paths of the original run (`/home/claude/acl`). Replace that path with `VA_ROOT`, or import `analysis_lib` and `stats_lib` from `code/` as the cells do.
3. Run the analysis cells in order. They load the answer table, compute the pooled funnel metrics, run the cluster bootstrap and write the CSV files in `tables/` and the figures in `figures/`.

A quick check that everything is wired correctly: the pooled P1 point estimate should be 0.0332, and P2, P3, W3 and P4 should be -0.0157, 0.0023, 0.0344 and 0.0116 (`tables/contrasts_haiku_judge.csv`, scope POOLED). Point estimates do not depend on the bootstrap seed.

The bootstrap uses 10,000 resamples and seed 20261220, so intervals reproduce exactly.

## Re-running generation or judging (costs money)

Nothing here is needed to reproduce the tables. If you want to regenerate answers or labels, see [code/README.md](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/code/README.md) for the script order and the shell drivers.

- Keys are read from `ANTHROPIC_API_KEY` and `OPENROUTER_API_KEY`, or from `~/.secrets/anthropic_key` and `~/.secrets/openrouter_key` (change the folder with `VA_SECRETS`). They are never printed or written.
- Every runner caches results by key, so an interrupted run resumes without paying twice.
- Every runner keeps a ledger and stops at a hard cap (`HARD_CAP_USD`, default 185, and `OR_CAP`, default 26).
- Model outputs are not deterministic. A re-run will not reproduce the answers, only the design.

## What it cost

| Item | Cost |
|---|---|
| Anthropic API, all Claude calls | $166.29 |
| of which Claude Haiku 5.5 | $30.16 (69,648 calls) |
| of which Claude Sonnet 5.5 | $89.03 (8,587 calls) |
| of which Claude Haiku 4.5 | $39.87 (6,240 calls) |
| of which Claude Opus 5.5 | $7.23 (178 calls, item authoring and a passage audit) |
| OpenRouter, GPT, Gemini, Gemma and embeddings | $14.92 |
| of which GPT 5.6 Luna | $6.94 |
| of which Gemini 2.5 Flash Lite | $5.56 |
| of which Gemma 4 31B | $2.42 |

## What has and has not been tested

- Every script compiles. The library modules import with no API key present.
- The headline contrasts were recomputed from the raw runs with the cleaned code, in a fresh process, and match the tables.
- The cleaned generation, judging and embedding scripts were **not** re-run end to end, because that spends money. The notebook has **not** been executed on a clean machine.
- The scripts that build the items need a clone of DebateQA at `/tmp/dqa`. They were run in an earlier form to build the data.

If something does not run, please open an issue with the error and your `VA_ROOT` layout.
