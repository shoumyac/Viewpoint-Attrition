"""OpenRouter runner (cross-family generators and judge). Separate ledger and cap from the Anthropic key."""
import asyncio, json, os, random, time
import httpx
from common import ROOT, RUNS, Runner, load_results, read_key

OR_API = 'https://openrouter.ai/api/v1/chat/completions'
OR_KEY = read_key('OPENROUTER_API_KEY', 'openrouter_key')
OR_LEDGER = RUNS / 'ledger_or.jsonl'
OR_CAP = float(os.environ.get('OR_CAP', '26'))
OR_EXTRA = {'openai/gpt-5.6-luna': {'reasoning': {'effort': 'none'}}}   # reasoning off (analysis plan)


def or_total():
    t = 0.0
    if OR_LEDGER.exists():
        for l in open(OR_LEDGER):
            try: t += json.loads(l)['cost']
            except Exception: pass
    return t


class ORRunner(Runner):
    def __init__(self, out_path, tag, concurrency=60, cap=None):
        super().__init__(out_path, tag, concurrency=concurrency, cap=OR_CAP if cap is None else cap)
        self.spent = or_total()
        self.lfout.close(); self.lfout = open(OR_LEDGER, 'a')

    async def _one(self, client, job):
        key = job['key']
        if key in self.done or self.stop: return
        if self.spent >= self.cap:
            self.stop = True; return
        msgs = []
        if job.get('system'): msgs.append({'role': 'system', 'content': job['system']})
        msgs.append({'role': 'user', 'content': job['user']})
        body = {'model': job['model'], 'max_tokens': job.get('max_tokens', 1000), 'messages': msgs, 'usage': {'include': True}}
        body.update(OR_EXTRA.get(job['model'], {})); body.update(job.get('extra', {}))
        if not OR_KEY:
            raise RuntimeError('No OpenRouter key: set OPENROUTER_API_KEY or put it in ~/.secrets/openrouter_key')
        headers = {'Authorization': 'Bearer ' + OR_KEY}
        async with self.sem:
            for attempt in range(9):
                if self.stop: return
                try:
                    r = await client.post(OR_API, json=body, headers=headers, timeout=240)
                except (httpx.TimeoutException, httpx.TransportError):
                    await asyncio.sleep(min(60, 2 ** attempt + random.random())); continue
                if r.status_code == 200:
                    d = r.json()
                    if 'choices' not in d or not d['choices']:
                        await asyncio.sleep(min(30, 2 ** attempt)); continue
                    ch = d['choices'][0]; u = d.get('usage', {}) or {}
                    text = (ch.get('message') or {}).get('content') or ''
                    c = float(u.get('cost') or 0.0); self.spent += c
                    rec = {'key': key, 'model': job['model'], 'text': text, 'stop': 'max_tokens' if ch.get('finish_reason') == 'length' else ch.get('finish_reason'),
                           'in': u.get('prompt_tokens', 0), 'out': u.get('completion_tokens', 0), 'reasoning': (u.get('completion_tokens_details') or {}).get('reasoning_tokens', 0),
                           'cost': c, 'meta': job.get('meta', {})}
                    self.fout.write(json.dumps(rec, ensure_ascii=False) + '\n'); self.fout.flush()
                    self.lfout.write(json.dumps({'t': time.time(), 'model': job['model'], 'tag': self.tag, 'in': rec['in'], 'out': rec['out'], 'cost': c}) + '\n'); self.lfout.flush()
                    self.done[key] = rec; self.n_done += 1
                    if self.n_done % self.verbose_every == 0:
                        print(f'[{self.tag}] {self.n_done} calls, OR spend ${self.spent:.2f}, {time.time()-self.t0:.0f}s', flush=True)
                    return
                msg = r.text[:300]
                if r.status_code in (429, 500, 502, 503, 504, 529, 408):
                    await asyncio.sleep(min(60, 2 ** attempt + random.random())); continue
                if r.status_code in (401, 402, 403):
                    print('FATAL OR ERROR', r.status_code, msg, flush=True); self.stop = True; return
                self.errors += 1
                self.fout.write(json.dumps({'key': key, 'error': msg, 'status': r.status_code}) + '\n'); self.fout.flush(); return
            self.errors += 1


def run_jobs_or(jobs, out_path, tag, concurrency=60, cap=None):
    r = ORRunner(out_path, tag, concurrency=concurrency, cap=cap)
    asyncio.run(r.run(jobs)); print(f'[{tag}] OR total ${or_total():.2f}')
    return r
