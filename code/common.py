"""Shared API runner for the ACL 2027 viewpoint-attrition study.

Design rules
- The API key is read from a private file, never printed, never written to outputs.
- Every call is appended to a ledger with token usage and computed cost.
- A hard spend cap stops all work when reached (ledger sum is the source of truth).
- Results are cached by key in JSONL files, so any run can be resumed safely.
"""
import asyncio, json, os, random, time, re
from pathlib import Path
import httpx

# Project root: the repository folder (parent of code/). Override with VA_ROOT. data/ and runs/ live under it.
ROOT = Path(os.environ.get('VA_ROOT') or Path(__file__).resolve().parent.parent)
RUNS = ROOT / 'runs'
RUNS.mkdir(exist_ok=True, parents=True)
LEDGER = RUNS / 'ledger.jsonl'
def read_key(env_name, file_name):
    """API key from the environment, else from ~/.secrets/<file_name> (override the folder with VA_SECRETS). Never printed or stored."""
    v = os.environ.get(env_name)
    if v:
        return v.strip()
    p = Path(os.environ.get('VA_SECRETS') or Path.home() / '.secrets') / file_name
    return p.read_text().strip() if p.exists() else None


KEY = read_key('ANTHROPIC_API_KEY', 'anthropic_key')
API = 'https://api.anthropic.com/v1/messages'

# USD per million tokens (input, output), base prices from the official pricing page, fetched 20 Dec 2026
PRICE = {
    'claude-haiku-5-5': (0.10, 0.50),
    'claude-sonnet-5-5': (2.0, 10.0),
    'claude-opus-5-5': (4.0, 20.0),
    'claude-haiku-4-5-20251001': (1.0, 5.0),
}
THINK_OFF = {
    'claude-haiku-5-5': {'thinking': {'type': 'disabled'}},
    'claude-sonnet-5-5': {'thinking': {'type': 'between_tools'}},
    'claude-opus-5-5': {'thinking': {'type': 'adaptive'}, 'output_config': {'effort': 'low'}},
    'claude-haiku-4-5-20251001': {'thinking': {'type': 'disabled'}},
}
HARD_CAP_USD = float(os.environ.get('HARD_CAP_USD', '185'))


def ledger_total():
    if not LEDGER.exists():
        return 0.0
    tot = 0.0
    with open(LEDGER) as f:
        for line in f:
            try:
                tot += json.loads(line)['cost']
            except Exception:
                pass
    return tot


def ledger_by(field='tag'):
    out = {}
    if not LEDGER.exists():
        return out
    with open(LEDGER) as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            k = r.get(field)
            d = out.setdefault(k, {'calls': 0, 'in': 0, 'out': 0, 'cost': 0.0})
            d['calls'] += 1; d['in'] += r['in']; d['out'] += r['out']; d['cost'] += r['cost']
    return out


def cost_of(model, usage):
    pin, pout = PRICE[model]
    i = usage.get('input_tokens', 0) + usage.get('cache_creation_input_tokens', 0) * 1.25 + usage.get('cache_read_input_tokens', 0) * 0.1
    o = usage.get('output_tokens', 0)
    return (i * pin + o * pout) / 1e6


class CapReached(Exception):
    pass


class Runner:
    def __init__(self, out_path, tag, concurrency=60, cap=None, verbose_every=500):
        self.out_path = Path(out_path)
        self.tag = tag
        self.sem = asyncio.Semaphore(concurrency)
        self.cap = HARD_CAP_USD if cap is None else cap
        self.spent = ledger_total()
        self.done = {}
        self.stop = False
        self.verbose_every = verbose_every
        self.n_done = 0
        self.t0 = time.time()
        self.errors = 0
        if self.out_path.exists():
            with open(self.out_path) as f:
                for line in f:
                    try:
                        r = json.loads(line)
                        if not r.get('error'):
                            self.done[r['key']] = r
                    except Exception:
                        pass
        self.fout = open(self.out_path, 'a')
        self.lfout = open(LEDGER, 'a')

    async def _one(self, client, job):
        key = job['key']
        if key in self.done or self.stop:
            return
        if self.spent >= self.cap:
            self.stop = True
            return
        body = {'model': job['model'], 'max_tokens': job.get('max_tokens', 1000),
                'messages': [{'role': 'user', 'content': job['user']}]}
        if job.get('system'):
            body['system'] = job['system']
        body.update(THINK_OFF.get(job['model'], {}))  # reasoning off for every call (analysis plan)
        body.update(job.get('extra', {}))
        if not KEY:
            raise RuntimeError('No Anthropic key: set ANTHROPIC_API_KEY or put it in ~/.secrets/anthropic_key')
        headers = {'x-api-key': KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'}
        async with self.sem:
            for attempt in range(9):
                if self.stop:
                    return
                try:
                    r = await client.post(API, json=body, headers=headers, timeout=180)
                except (httpx.TimeoutException, httpx.TransportError):
                    await asyncio.sleep(min(60, 2 ** attempt + random.random()))
                    continue
                if r.status_code == 200:
                    d = r.json()
                    text = ''.join(b.get('text', '') for b in d.get('content', []) if b.get('type') == 'text')
                    u = d.get('usage', {})
                    c = cost_of(job['model'], u)
                    self.spent += c
                    rec = {'key': key, 'model': job['model'], 'text': text, 'stop': d.get('stop_reason'),
                           'in': u.get('input_tokens', 0), 'out': u.get('output_tokens', 0), 'cost': c,
                           'meta': job.get('meta', {})}
                    self.fout.write(json.dumps(rec, ensure_ascii=False) + '\n'); self.fout.flush()
                    self.lfout.write(json.dumps({'t': time.time(), 'model': job['model'], 'tag': self.tag,
                                                 'in': rec['in'], 'out': rec['out'], 'cost': c}) + '\n'); self.lfout.flush()
                    self.done[key] = rec
                    self.n_done += 1
                    if self.n_done % self.verbose_every == 0:
                        print(f'[{self.tag}] {self.n_done} calls, run spend so far ${self.spent:.2f}, {time.time()-self.t0:.0f}s', flush=True)
                    return
                msg = r.text[:300]
                if r.status_code in (429, 500, 502, 503, 504, 529):
                    ra = r.headers.get('retry-after')
                    await asyncio.sleep(float(ra) if ra else min(60, 2 ** attempt + random.random()))
                    continue
                if 'credit balance' in msg.lower() or r.status_code in (401, 402, 403):
                    print('FATAL API ERROR', r.status_code, msg, flush=True)
                    self.stop = True
                    return
                self.errors += 1
                self.fout.write(json.dumps({'key': key, 'error': msg, 'status': r.status_code}) + '\n'); self.fout.flush()
                return
            self.errors += 1

    async def run(self, jobs):
        limits = httpx.Limits(max_connections=200, max_keepalive_connections=100)
        async with httpx.AsyncClient(limits=limits) as client:
            await asyncio.gather(*[self._one(client, j) for j in jobs])
        self.fout.close(); self.lfout.close()
        print(f'[{self.tag}] finished: {self.n_done} new calls, errors={self.errors}, ledger total ${ledger_total():.2f}, stopped_by_cap={self.stop}', flush=True)


def run_jobs(jobs, out_path, tag, concurrency=60, cap=None):
    r = Runner(out_path, tag, concurrency=concurrency, cap=cap)
    asyncio.run(r.run(jobs))
    return r


def load_results(path):
    res = {}
    p = Path(path)
    if not p.exists():
        return res
    with open(p) as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if not r.get('error'):
                res[r['key']] = r
    return res


def parse_json(text):
    """Extract the first JSON object or array from model text."""
    t = text.strip()
    t = re.sub(r'^```(?:json)?\s*', '', t)
    t = re.sub(r'\s*```\s*$', '', t)
    for opener, closer in (('{', '}'), ('[', ']')):
        i = t.find(opener)
        j = t.rfind(closer)
        if i != -1 and j > i:
            try:
                return json.loads(t[i:j + 1])
            except Exception:
                continue
    return None
