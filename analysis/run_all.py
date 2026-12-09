import numpy as np, datetime as dt, json, sys
import trail as T

PHASES = list(range(0, 360, 30))      # initial partner-1 mean anomaly (study gives none): scanned, not tuned
EPOCHS = [dt.datetime(2028, 1, 1), dt.datetime(2028, 4, 1), dt.datetime(2028, 7, 1), dt.datetime(2028, 10, 1)]
ALLOWS = [300, 600, 1200, 1800]
out = []


def P(*a):
    s = ' '.join(str(x) for x in a)
    print(s)
    out.append(s)


def agg(L):
    """L: list of per-phase lat arrays (s). pooled stats + per-phase mean range"""
    pooled = np.concatenate([np.array(l) for l in L])
    fin = pooled[np.isfinite(pooled)]
    pm = [np.nanmean(l) / 3600 for l in L if len(l)]
    return dict(n_per_run=[len(l) for l in L], mean_h=fin.mean() / 3600, max_h=fin.max() / 3600,
                shares=T.shares(pooled), undelivered=int((~np.isfinite(pooled)).sum()),
                pm_min=min(pm), pm_max=max(pm))


def fmt(a):
    n = a['n_per_run']
    sh = ' '.join('%s:%3.0f%%' % ((str(k) + 'm' if k < 60 else str(k // 60) + 'h'), 100 * v) for k, v in a['shares'].items())
    return 'obs/run mean %.1f [%d-%d] | mean %.2f h (per-phase %.2f-%.2f) max %.1f h | %s | undelivered %d' % (
        np.mean(n), min(n), max(n), a['mean_h'], a['pm_min'], a['pm_max'], a['max_h'], sh, a['undelivered'])


def lats(R, **kw):
    return np.array([x['lat'] for x in T.latencies(R, **kw)])


res = {}
for ep in EPOCHS:
    runs = {'baseline': [], 'alt': []}
    for M0 in PHASES:
        runs['baseline'].append(T.run('baseline', ep, M0))
        runs['alt'].append(T.run('alt', ep, M0))
    res[ep] = runs
    P('=== epoch', ep.date(), 'RAAN %.2f deg' % T.raan_for_ltan(T.jd_of(ep)))
    for kind in ('baseline', 'alt'):
        for st in ('both', 'philsa'):
            for al in ALLOWS:
                a = agg([lats(R, allow=al, stations=st) for R in runs[kind]])
                P('%-8s %-6s allow %2dmin | %s' % (kind, st, al // 60, fmt(a)))

# ---- Validation detail at 1 Jan 2028, 10 min
ep = EPOCHS[0]
runs = res[ep]
P('\n=== VALIDATION (1 Jan 2028, allowance 10 min), ring at 750 km')
es = np.array([r for R in runs['baseline'] for r in T.enc_stats(R)])
P('ring encounters/partner/week %.1f (range %.0f-%.0f); mean encounter %.1f min; mean wait %.2f h; contact fraction %.3f' % (
    es[:, 0].mean(), es[:, 0].min(), es[:, 0].max(), es[:, 1].mean(), es[:, 2].mean(), es[:, 3].mean()))
for em, pm in (('B', 'P1'), ('B', 'P2'), ('A', 'P1'), ('A', 'P2')):
    for st in ('both', 'philsa'):
        a = agg([lats(R, allow=600, enc_mode=em, pass_mode=pm, stations=st) for R in runs['baseline']])
        P('enc %s pass %s %-6s | %s' % (em, pm, st, fmt(a)))
P('per-phase obs counts (baseline):', [len(R['obs']) for R in runs['baseline']])
P('per-phase mean latency h, both:', ['%.2f' % (np.nanmean(lats(R, stations="both")) / 3600) for R in runs['baseline']])
P('per-phase mean latency h, philsa:', ['%.2f' % (np.nanmean(lats(R, stations="philsa")) / 3600) for R in runs['baseline']])

# ---- Alternative detail
P('\n=== ALTERNATIVE detail (1 Jan 2028 and all epochs pooled), allowance 10 min')
for label, eps in (('1 Jan', [EPOCHS[0]]), ('all 4 epochs', EPOCHS)):
    fr = []
    ph = []
    pa = []
    for e in eps:
        for R in res[e]['alt']:
            for k in range(3):
                fr.append(R['isl'][('P%d' % k, 'A%d' % k)][0].mean())
            for x in T.latencies(R, stations='philsa'):
                ph.append(x['philsa_at_obs'])
            for x in T.latencies(R, stations='both'):
                pa.append(x['philsa_at_obs'])
    P(label, 'partner-companion ISL usable fraction mean %.4f min %.4f; companion above 10 deg at a PhilSA station at observation: %.1f%% of %d obs' % (
        np.mean(fr), np.min(fr), 100 * np.mean(ph), len(ph)))
# distribution of the alt latencies (1 Jan)
for st in ('philsa', 'both'):
    l = np.concatenate([lats(R, stations=st) for R in res[EPOCHS[0]]['alt']]) / 60
    P('alt', st, 'latency minutes: min %.1f median %.1f mean %.1f p90 %.1f max %.1f' % (l.min(), np.median(l), l.mean(), np.percentile(l, 90), l.max()))
open('results.txt', 'w', encoding='utf-8').write('\n'.join(out))
