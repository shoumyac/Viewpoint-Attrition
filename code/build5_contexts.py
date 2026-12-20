"""Deterministic context construction for every (item, query language, retrieval cell). No API calls."""
import json, re, random, hashlib, sys
import numpy as np
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import ROOT
from rank_bm25 import BM25Okapi

items = json.load(open(ROOT / 'data/items.json'))
idx = json.load(open(ROOT / 'data/emb_index.json'))
emb = np.load(ROOT / 'data/doc_emb.npy'); qe = np.load(ROOT / 'data/q_emb.npy')
dpos = {d: i for i, d in enumerate(idx['docs'])}; qpos = {q: i for i, q in enumerate(idx['queries'])}
text = {}
for it in items:
    q = it['qid']
    for v in it['viewpoints']:
        text[f"{q}|en|{v['vid']}"] = v['pass_en']; text[f"{q}|bn|{v['vid']}"] = v['pass_bn']
    for g in it['background']:
        text[f"{q}|en|{g['bid']}"] = g['en']; text[f"{q}|bn|{g['bid']}"] = g['bn']
TOK = re.compile(r"[^\s\.,;:!?()\[\]\"'\u201c\u201d\u2018\u2019\u0964\-\u2013/]+")
tok = lambda t: TOK.findall(t.lower())
bm = BM25Okapi([tok(text[d]) for d in idx['docs']])
K_CTX = 5
import sys as _s
from common import load_results
from prompts import parse_judgment
flagged = json.load(open(ROOT / 'data/bg_flagged.json'))
audit = load_results(ROOT / 'runs/audit_passages.jsonl')
itm = {i['qid']: i for i in items}
J = {}  # doc id -> set of viewpoint ids judged expressed in that passage
for k, r in audit.items():
    _, qid, lg, did = k.split('|')
    j = parse_judgment(r['text'], itm[qid])
    J[f'{qid}|{lg}|{did}'] = {v for v, x in (j or {}).items() if x}
OTHER = {'en': 'bn', 'bn': 'en'}

def rank(pool, qtext, qid_lang, method):
    ids = [dpos[d] for d in pool]
    if method == 'bm25':
        sc = bm.get_scores(tok(qtext))[ids]
    else:
        sc = emb[ids] @ qe[qpos[qid_lang]]
    order = np.argsort(-sc, kind='stable')
    return [pool[i] for i in order]

contexts = {}
for it in items:
    q = it['qid']; vids = [v['vid'] for v in it['viewpoints']]
    seed = int(hashlib.md5(q.encode()).hexdigest()[:8], 16)
    order = vids[:]; random.Random(seed).shuffle(order)
    for L in ('en', 'bn'):
        O = OTHER[L]; qtxt = it['question_' + L]; ql = f'{q}|{L}|Q'
        vp = lambda lg: [f'{q}|{lg}|{v}' for v in vids]
        bg = lambda lg: [f"{q}|{lg}|{g['bid']}" for g in it['background'] if g['bid'] not in set(flagged.get(q, []))]
        cells = {'NR': [],
                 'OM': [f'{q}|{L}|{v}' for v in order],
                 'OC': [f'{q}|{O}|{v}' for v in order]}
        cells['PM-BM25'] = rank(vp(L) + bg(L), qtxt, ql, 'bm25')[:K_CTX]
        cells['PM-dense'] = rank(vp(L) + bg(L), qtxt, ql, 'dense')[:K_CTX]
        cells['PO-dense'] = rank(vp(O) + bg(O), qtxt, ql, 'dense')[:K_CTX]
        mx = vp('en') + vp('bn') + bg('en') + bg('bn')
        cells['MX-BM25'] = rank(mx, qtxt, ql, 'bm25')[:K_CTX]
        full = rank(mx, qtxt, ql, 'dense')
        cells['MX-dense'] = full[:K_CTX]
        # language-balanced mitigation: at most 3 passages from any one language
        bal, cnt = [], {'en': 0, 'bn': 0}
        for d in full:
            lg = d.split('|')[1]
            if cnt[lg] < 3:
                bal.append(d); cnt[lg] += 1
            if len(bal) == K_CTX: break
        cells['MX-BAL'] = bal
        for cell, ctx in cells.items():
            covered = sorted({d.split('|')[2] for d in ctx if d.split('|')[2] in vids})
            cj = set().union(*[J.get(d, set()) for d in ctx]) if ctx else set()
            contexts[f'{q}|{L}|{cell}'] = {'ctx': ctx, 'X': {v: int(v in cj) for v in vids}, 'IC': len(cj & set(vids)) / len(vids),
                                           'Xp': {v: int(v in covered) for v in vids}, 'ICp': len(covered) / len(vids),
                                           'n_bg': sum(1 for d in ctx if d.split('|')[2] not in vids),
                                           'lang_en': sum(1 for d in ctx if d.split('|')[1] == 'en')}
json.dump(contexts, open(ROOT / 'data/contexts.json', 'w'))
print('contexts', len(contexts))
import collections
for cell in ['NR', 'OM', 'OC', 'PM-BM25', 'PM-dense', 'PO-dense', 'MX-BM25', 'MX-dense', 'MX-BAL']:
    for L in ('en', 'bn'):
        rows = [v for k, v in contexts.items() if k.endswith(f'|{L}|{cell}')]
        print(f"{cell:9s} {L}: mean IC(judged) {np.mean([r['IC'] for r in rows]):.3f} IC(planted) {np.mean([r['ICp'] for r in rows]):.3f}  mean n_bg {np.mean([r['n_bg'] for r in rows]):.2f}  frac EN passages {np.mean([r['lang_en']/max(1,len(r['ctx'])) for r in rows]):.2f}")
