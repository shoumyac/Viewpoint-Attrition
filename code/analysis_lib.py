import json, re, sys, glob
import numpy as np, pandas as pd
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from iolib import ROOT, RUNS, load_results, parse_json, parse_judgment

items = {i['qid']: i for i in json.load(open(ROOT / 'data/items.json'))}
ctxs = json.load(open(ROOT / 'data/contexts.json'))
BN = re.compile(r'[\u0980-\u09FF]'); LAT = re.compile(r'[A-Za-z]')
GEN_SHORT = {'claude-haiku-5-5': 'Haiku5.5', 'claude-haiku-4-5-20251001': 'Haiku4.5', 'claude-sonnet-5-5': 'Sonnet5.5',
             'openai/gpt-5.6-luna': 'GPT5.6-Luna', 'google/gemini-2.5-flash-lite': 'Gemini2.5-FL', 'google/gemma-4-31b-it': 'Gemma4-31B', 'qwen/qwen3.7-flash': 'Qwen3.7-Flash'}


def load_gen(pattern):
    out = {}
    for fp in glob.glob(str(RUNS / pattern)):
        out.update(load_results(fp))
    return out


def load_judge(pattern):
    out = {}
    for fp in glob.glob(str(RUNS / pattern)):
        for k, r in load_results(fp).items():
            out[r['meta']['gen_key']] = r   # one judgment per generation key (last wins)
    return out


def answer_table(gen, judge, use_planted=False):
    rows = []
    for k, g in gen.items():
        j = judge.get(k)
        if j is None: continue
        m = g['meta']; it = items[m['qid']]
        base = m['cell'][:-3] if m['cell'].endswith(('+PL', '+LM')) else m['cell']
        c = ctxs[f"{m['qid']}|{m['L']}|{base}"]
        Xd = c['Xp'] if use_planted else c['X']
        y = parse_judgment(j['text'], it)
        txt = g['text']; b = len(BN.findall(txt)); l = len(LAT.findall(txt))
        row = {'key': k, 'qid': m['qid'], 'L': m['L'], 'cell': m['cell'], 'gen': GEN_SHORT.get(m['gen'], m['gen']), 's': m['s'], 'K': len(it['viewpoints']),
               'origin': it['origin'], 'out_tok': g['out'], 'trunc': g['stop'] == 'max_tokens', 'bn_frac': b / max(1, b + l), 'parsed': y is not None}
        if y is not None:
            vids = [v['vid'] for v in it['viewpoints']]
            X = np.array([Xd[v] for v in vids]); Y = np.array([y[v] for v in vids])
            row.update(IC=X.mean(), AC=Y.mean(), XY=int((X * Y).sum()), Xn=int(X.sum()), LY=int(((1 - X) * Y).sum()), Ln=int((1 - X).sum()))
        rows.append(row)
    return pd.DataFrame(rows)


def agg_cell(df):
    """question-level aggregates: R = sum XY / sum X, Lk = sum (1-X)Y / sum (1-X), AC, IC (pooled over samples)."""
    d = df[df.parsed].groupby(['gen', 'qid', 'L', 'cell']).agg(IC=('IC', 'mean'), AC=('AC', 'mean'), XY=('XY', 'sum'), Xn=('Xn', 'sum'), LY=('LY', 'sum'), Ln=('Ln', 'sum'), n=('AC', 'size')).reset_index()
    d['R'] = np.where(d.Xn > 0, d.XY / d.Xn.replace(0, np.nan), np.nan)
    d['Lk'] = np.where(d.Ln > 0, d.LY / d.Ln.replace(0, np.nan), np.nan)
    return d


def kappa(a, b):
    a = np.asarray(a); b = np.asarray(b)
    po = (a == b).mean(); pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return (po - pe) / (1 - pe) if pe < 1 else np.nan
