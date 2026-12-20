"""Keyless I/O helpers for analysis (no API credentials are read here)."""
import json, os, re
from pathlib import Path
ROOT = Path(os.environ.get('VA_ROOT') or Path(__file__).resolve().parent.parent); RUNS = ROOT / 'runs'

def load_results(path):
    res = {}; p = Path(path)
    if not p.exists(): return res
    with open(p) as f:
        for line in f:
            try: r = json.loads(line)
            except Exception: continue
            if not r.get('error'): res[r['key']] = r
    return res

def parse_json(text):
    t = text.strip(); t = re.sub(r'^```(?:json)?\s*', '', t); t = re.sub(r'\s*```\s*$', '', t)
    for o, c in (('{', '}'), ('[', ']')):
        i = t.find(o); j = t.rfind(c)
        if i != -1 and j > i:
            try: return json.loads(t[i:j + 1])
            except Exception: continue
    return None

def parse_judgment(text, item):
    j = parse_json(text)
    if not isinstance(j, dict): return None
    out = {}
    for v in item['viewpoints']:
        e = j.get(v['vid'])
        if isinstance(e, dict) and isinstance(e.get('expressed'), bool): out[v['vid']] = 1 if e['expressed'] else 0
        elif isinstance(e, bool): out[v['vid']] = 1 if e else 0
        else: return None
    return out
