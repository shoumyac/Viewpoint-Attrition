import json, sys, argparse, random
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *
from orcommon import run_jobs_or
from prompts import gen_prompt

ap = argparse.ArgumentParser()
ap.add_argument('--model', required=True)
ap.add_argument('--cells', required=True, help='comma list; suffix +PL for plurality prompt')
ap.add_argument('--samples', type=int, default=1)
ap.add_argument('--qids', default='all', help="'all', 'first:N', or comma list or file:path")
ap.add_argument('--langs', default='en,bn')
ap.add_argument('--tag', required=True)
ap.add_argument('--conc', type=int, default=80)
ap.add_argument('--cap', type=float, default=None)
ap.add_argument('--max_tokens', type=int, default=4096)
ap.add_argument('--dry', action='store_true')
a = ap.parse_args()

items = json.load(open(ROOT / 'data/items.json'))
ctx = json.load(open(ROOT / 'data/contexts.json'))
text = {}
for it in items:
    q = it['qid']
    for v in it['viewpoints']:
        text[f"{q}|en|{v['vid']}"] = v['pass_en']; text[f"{q}|bn|{v['vid']}"] = v['pass_bn']
    for g in it['background']:
        text[f"{q}|en|{g['bid']}"] = g['en']; text[f"{q}|bn|{g['bid']}"] = g['bn']
if a.qids == 'all': sel = items
elif a.qids.startswith('first:'): sel = items[:int(a.qids[6:])]
elif a.qids.startswith('file:'):
    keep = set(json.load(open(a.qids[5:]))); sel = [i for i in items if i['qid'] in keep]
else:
    keep = set(a.qids.split(',')); sel = [i for i in items if i['qid'] in keep]
jobs = []
for it in sel:
    for L in a.langs.split(','):
        for cell in a.cells.split(','):
            plural = cell.endswith('+PL'); lm = cell.endswith('+LM'); base = cell[:-3] if (plural or lm) else cell
            c = ctx[f"{it['qid']}|{L}|{base}"]
            passages = [text[d] for d in c['ctx']]
            prompt = gen_prompt(it['question_' + L], L, passages, plural=plural)
            if lm and L == 'bn':   # length-matched variant (post-hoc check): Bangla target 375 words instead of 250
                assert 'প্রায় ২৫০ শব্দের' in prompt; prompt = prompt.replace('প্রায় ২৫০ শব্দের', 'প্রায় ৩৭৫ শব্দের')
            for s in range(a.samples):
                jobs.append({'key': f"g|{a.model}|{it['qid']}|{L}|{cell}|s{s}", 'model': a.model, 'user': prompt, 'max_tokens': a.max_tokens,
                             'meta': {'qid': it['qid'], 'L': L, 'cell': cell, 's': s, 'gen': a.model}})
print('jobs', len(jobs))
if a.dry:
    n_in = sum(len(j['user']) for j in jobs); print('chars', n_in); sys.exit()
out = RUNS / f'gen_{a.tag}.jsonl'
run_jobs_or(jobs, out, f'gen_{a.tag}', concurrency=a.conc, cap=a.cap)
