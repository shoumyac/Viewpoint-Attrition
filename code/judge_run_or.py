import json, sys, argparse, glob
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *
from orcommon import run_jobs_or
from prompts import judge_prompt, JUDGE_SYSTEM

ap = argparse.ArgumentParser()
ap.add_argument('--judge', required=True)
ap.add_argument('--gen_files', required=True, help='glob of gen jsonl files')
ap.add_argument('--tag', required=True)
ap.add_argument('--sample', type=float, default=1.0, help='fraction of answers (deterministic by hash)')
ap.add_argument('--gens', default=None, help='comma list of generator models to include')
ap.add_argument('--conc', type=int, default=80)
ap.add_argument('--cap', type=float, default=None)
ap.add_argument('--repeat', type=int, default=0, help='replicate index (for test-retest)')
a = ap.parse_args()
import hashlib
items = {i['qid']: i for i in json.load(open(ROOT / 'data/items.json'))}
jobs = []
for fp in sorted(glob.glob(a.gen_files)):
    for k, r in load_results(fp).items():
        m = r['meta']
        if a.gens and m['gen'] not in a.gens.split(','): continue
        if a.sample < 1.0 and int(hashlib.md5(k.encode()).hexdigest()[:8], 16) / 0xffffffff >= a.sample: continue
        if not r['text'].strip(): continue
        jobs.append({'key': f"j|{a.judge}|{a.repeat}|{k}", 'model': a.judge, 'system': JUDGE_SYSTEM,
                     'user': judge_prompt(items[m['qid']], r['text']), 'max_tokens': 1200, 'meta': {'gen_key': k, **m}})
print('judge jobs', len(jobs))
out = RUNS / f'judge_{a.tag}.jsonl'
run_jobs_or(jobs, out, f'judge_{a.tag}', concurrency=a.conc, cap=a.cap)
