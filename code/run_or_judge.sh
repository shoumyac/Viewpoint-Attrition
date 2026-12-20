#!/bin/bash
cd "${VA_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"   # repository root (or set VA_ROOT)
for t in luna gemini25fl gemma4; do
  python3 code/judge_run.py --judge claude-haiku-5-5 --gen_files "runs/gen_${t}.jsonl" --tag ${t}_by_haiku55 --conc 100
done
echo OR_JUDGE_DONE
