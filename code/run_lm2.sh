#!/bin/bash
# post-hoc length check extended to the other four generators (Bangla prompts ask for about 375 words)
cd "${VA_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"   # repository root (or set VA_ROOT)
C=OM+LM,OC+LM,MX-dense+LM,NR+LM
python3 code/gen_run.py --model claude-sonnet-5-5 --cells $C --langs bn --samples 1 --tag lm_sonnet55 --conc 60
python3 code/gen_run_or.py --model openai/gpt-5.6-luna --cells $C --langs bn --samples 3 --tag lm_luna --conc 60
python3 code/gen_run_or.py --model google/gemini-2.5-flash-lite --cells $C --langs bn --samples 3 --tag lm_gemini25fl --conc 60
python3 code/gen_run_or.py --model google/gemma-4-31b-it --cells $C --langs bn --samples 3 --tag lm_gemma4 --conc 60
python3 code/judge_run.py --judge claude-haiku-5-5 --gen_files 'runs/gen_lm_*.jsonl' --tag lm_by_haiku55 --conc 150
echo LM2_DONE
