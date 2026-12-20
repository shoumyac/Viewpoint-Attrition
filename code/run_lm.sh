#!/bin/bash
cd "${VA_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"   # repository root (or set VA_ROOT)
python3 code/gen_run.py --model claude-haiku-5-5 --cells OM+LM,OC+LM,MX-dense+LM,NR+LM --langs bn --samples 3 --tag lm_haiku55 --conc 150
python3 code/gen_run.py --model claude-haiku-4-5-20251001 --cells OM+LM,OC+LM,MX-dense+LM,NR+LM --langs bn --samples 2 --tag lm_haiku45 --conc 100
python3 code/judge_run.py --judge claude-haiku-5-5 --gen_files 'runs/gen_lm_*.jsonl' --tag lm_by_haiku55 --conc 150
echo LM_DONE
