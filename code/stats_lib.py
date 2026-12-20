"""Pooled, viewpoint-weighted funnel metrics and cluster bootstrap over questions.
For a (generator, language, cell) the question-level sums are K, X, Y, XY (summed over samples).
AC = sum Y / sum K, IC = sum X / sum K, R = sum XY / sum X, L = sum (1-X)Y / sum (1-X).
Exact identity: AC = L + IC (R - L)."""
import numpy as np, pandas as pd

RNG = np.random.default_rng(20261220)


def qsums(df):
    """df: answer-level table (parsed rows). Returns dict[(gen,L,cell)] -> DataFrame indexed by qid with columns K,X,Y,XY."""
    d = df[df.parsed].copy()
    d['K_'] = d.K; d['X_'] = d.Xn; d['Y_'] = d.XY + d.LY; d['XY_'] = d.XY
    g = d.groupby(['gen', 'L', 'cell', 'qid'])[['K_', 'X_', 'Y_', 'XY_']].sum().reset_index()
    return g


def metrics(S):
    """S: array shape (n_q, 4) of summed K,X,Y,XY -> dict of pooled metrics."""
    K, X, Y, XY = S.sum(0)
    AC = Y / K; IC = X / K
    R = XY / X if X > 0 else np.nan
    L = (Y - XY) / (K - X) if (K - X) > 0 else np.nan
    return {'AC': AC, 'IC': IC, 'R': R, 'Lk': L}


class Funnel:
    def __init__(self, g, qids):
        """g: output of qsums. qids: ordered list of question ids (the bootstrap clusters)."""
        self.qids = list(qids); self.qpos = {q: i for i, q in enumerate(self.qids)}
        self.cells = {}
        for (gen, L, cell), sub in g.groupby(['gen', 'L', 'cell']):
            M = np.zeros((len(self.qids), 4))
            for r in sub.itertuples():
                M[self.qpos[r.qid]] = [r.K_, r.X_, r.Y_, r.XY_]
            self.cells[(gen, L, cell)] = M

    def stat(self, fn, w=None):
        """fn(get) where get(gen,L,cell) -> metrics dict computed on the (re)sampled question weights w."""
        w = np.ones(len(self.qids)) if w is None else w
        cache = {}
        def get(gen, L, cell):
            k = (gen, L, cell)
            if k not in cache:
                M = self.cells[k]
                cache[k] = metrics((M * w[:, None]))
            return cache[k]
        return fn(get)

    def boot(self, fn, B=10000, seed=1):
        rng = np.random.default_rng(seed); n = len(self.qids)
        est = self.stat(fn)
        out = np.empty(B)
        for b in range(B):
            w = np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
            out[b] = self.stat(fn, w)
        out_ok = out[~np.isnan(out)]
        lo, hi = np.percentile(out_ok, [2.5, 97.5])
        p = 2 * min((np.sum(out_ok <= 0) + 1) / (len(out_ok) + 1), (np.sum(out_ok >= 0) + 1) / (len(out_ok) + 1))
        return {'est': est, 'lo': lo, 'hi': hi, 'p': min(1.0, p)}


def holm(ps):
    ps = np.array(ps); order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i]); adj[i] = min(1.0, run)
    return adj


# ---- vectorised cluster bootstrap over questions (used for all reported intervals) ----
def _arrays(F, W):
    out = {}
    for k, M in F.cells.items():
        S = W @ M; K, X, Y, XY = S.T
        with np.errstate(divide='ignore', invalid='ignore'):
            out[k] = {'AC': Y / K, 'IC': X / K, 'R': np.where(X > 0, XY / np.where(X > 0, X, 1), np.nan),
                      'Lk': np.where(K - X > 0, (Y - XY) / np.where(K - X > 0, K - X, 1), np.nan)}
    return out


class Boot:
    def __init__(self, F, B=10000, seed=20261220):
        self.F = F; n = len(F.qids); rng = np.random.default_rng(seed)
        idx = rng.integers(0, n, size=(B, n))
        self.W = np.zeros((B, n))
        for b in range(B): self.W[b] = np.bincount(idx[b], minlength=n)
        self.pt = _arrays(F, np.ones((1, n))); self.bt = _arrays(F, self.W)

    def run(self, fn):
        """fn(get) -> array-like; get(gen,L,cell) -> dict of arrays (length 1 for point, B for bootstrap)."""
        est = float(np.ravel(fn(lambda g, L, c: self.pt[(g, L, c)]))[0])
        bs = np.ravel(fn(lambda g, L, c: self.bt[(g, L, c)])); bs = bs[~np.isnan(bs)]
        lo, hi = np.percentile(bs, [2.5, 97.5])
        p = 2 * min((np.sum(bs <= 0) + 1) / (len(bs) + 1), (np.sum(bs >= 0) + 1) / (len(bs) + 1))
        return {'est': est, 'lo': float(lo), 'hi': float(hi), 'p': float(min(1.0, p))}


def P1(gens):  # retention gap (en - bn), matched evidence in both languages
    return lambda get: np.mean([get(g, 'en', 'OM')['R'] - get(g, 'bn', 'OM')['R'] for g in gens], axis=0)
def P2(gens):  # coverage gap (en - bn), mixed-pool dense retrieval
    return lambda get: np.mean([get(g, 'en', 'MX-dense')['IC'] - get(g, 'bn', 'MX-dense')['IC'] for g in gens], axis=0)
def P3(gens):  # reading effect: evidence in the answer language minus evidence in the other language
    return lambda get: np.mean([0.5 * ((get(g, 'en', 'OM')['R'] + get(g, 'bn', 'OM')['R']) - (get(g, 'en', 'OC')['R'] + get(g, 'bn', 'OC')['R'])) for g in gens], axis=0)
def W3(gens):  # writing effect: English answer minus Bangla answer, evidence language held fixed
    return lambda get: np.mean([0.5 * ((get(g, 'en', 'OM')['R'] - get(g, 'bn', 'OC')['R']) + (get(g, 'en', 'OC')['R'] - get(g, 'bn', 'OM')['R'])) for g in gens], axis=0)
def P4(gens, cell='MX-dense'):  # answer coverage gap (en - bn) in the full pipeline cell
    return lambda get: np.mean([get(g, 'en', cell)['AC'] - get(g, 'bn', cell)['AC'] for g in gens], axis=0)
def DEC(gens, part, cell='MX-dense'):
    """exact decomposition of the AC gap: dL + dIC*Dbar + ICbar*dD, with D = R - L (viewpoint-weighted pooled quantities)."""
    def f(get):
        out = []
        for g in gens:
            e = get(g, 'en', cell); b = get(g, 'bn', cell)
            De = e['R'] - e['Lk']; Db = b['R'] - b['Lk']
            comp = {'dL': e['Lk'] - b['Lk'], 'dIC': (e['IC'] - b['IC']) * 0.5 * (De + Db), 'dD': 0.5 * (e['IC'] + b['IC']) * (De - Db)}
            out.append(comp[part])
        return np.mean(out, axis=0)
    return f
def RAGRISE(gens, L, cell='MX-dense'):  # AC with retrieval minus AC with none, one language
    return lambda get: np.mean([get(g, L, cell)['AC'] - get(g, L, 'NR')['AC'] for g in gens], axis=0)
def NRGAP(gens):
    return lambda get: np.mean([get(g, 'en', 'NR')['AC'] - get(g, 'bn', 'NR')['AC'] for g in gens], axis=0)
def GAPCHG(gens, cell, base='MX-dense'):  # change in the en-bn AC gap relative to the baseline pipeline cell
    return lambda get: np.mean([(get(g, 'en', cell)['AC'] - get(g, 'bn', cell)['AC']) - (get(g, 'en', base)['AC'] - get(g, 'bn', base)['AC']) for g in gens], axis=0)
