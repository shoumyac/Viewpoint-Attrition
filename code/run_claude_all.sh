#!/bin/bash
cd "${VA_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"   # repository root (or set VA_ROOT)
CELLS="NR,OM,OC,PM-BM25,PM-dense,PO-dense,MX-BM25,MX-dense,MX-BAL,MX-dense+PL,NR+PL"
CELLS_S="NR,OM,OC,PM-BM25,PM-dense,PO-dense,MX-BM25,MX-dense,MX-BAL,MX-dense+PL"
python3 code/gen_run.py --model claude-haiku-5-5 --cells $CELLS --samples 3 --tag haiku55 --conc 200
python3 code/judge_run.py --judge claude-haiku-5-5 --gen_files "runs/gen_haiku55.jsonl" --tag h55_by_haiku55 --conc 200
python3 code/gen_run.py --model claude-haiku-4-5-20251001 --cells $CELLS --samples 2 --tag haiku45 --conc 200
python3 code/judge_run.py --judge claude-haiku-5-5 --gen_files "runs/gen_haiku45.jsonl" --tag h45_by_haiku55 --conc 200
python3 code/gen_run.py --model claude-sonnet-5-5 --cells $CELLS_S --samples 1 --tag sonnet55 --conc 200
python3 code/judge_run.py --judge claude-haiku-5-5 --gen_files "runs/gen_sonnet55.jsonl" --tag s55_by_haiku55 --conc 200
echo ALL_CLAUDE_DONE
