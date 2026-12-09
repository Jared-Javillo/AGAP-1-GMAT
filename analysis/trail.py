"""Indicative Keplerian + J2-secular orbit/access/latency model for the AGAP-1 trade.
NOT GMAT. No drag, no station-keeping, no short-period J2, no precession/nutation."""
import numpy as np
import datetime as dt

MU = 398600.4415
RE = 6378.14
J2 = 1.08263e-3
F = 1 / 298.257223563
E2 = F * (2 - F)
GRAZE = 6478.14


def jd_of(d):
    return (d - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400 + 2451545.0


def mean_sun_ra_deg(jd):
    return (280.460 + 0.9856474 * (jd - 2451545.0)) % 360


def raan_for_ltan(jd, ltan_h=17 + 16 / 60):
    return (mean_sun_ra_deg(jd) + (ltan_h - 12) * 15) % 360


def gmst_deg(jd):
    return (280.46061837 + 360.98564736629 * (jd - 2451545.0)) % 360


class Sat:
    def __init__(s, alt, inc, raan, M0, argp=0.0, e=0.001):
        s.a = RE + alt
        s.e = e
        s.i = np.radians(inc)
        s.raan0 = np.radians(raan)
        s.M0 = np.radians(M0)
        s.w0 = np.radians(argp)
        p = s.a * (1 - e * e)
        n = np.sqrt(MU / s.a ** 3)
        k = J2 * (RE / p) ** 2
        si = np.sin(s.i)
        s.n = n
        s.Mdot = n * (1 + 0.75 * k * np.sqrt(1 - e * e) * (2 - 3 * si * si))
        s.wdot = 0.75 * n * k * (4 - 5 * si * si)
        s.Odot = -1.5 * n * k * np.cos(s.i)

    def eci(s, t):
        t = np.asarray(t, float)
        M = s.M0 + s.Mdot * t
        w = s.w0 + s.wdot * t
        O = s.raan0 + s.Odot * t
        E = M.copy()
        for _ in range(6):
            E = E - (E - s.e * np.sin(E) - M) / (1 - s.e * np.cos(E))
        x = s.a * (np.cos(E) - s.e)
        y = s.a * np.sqrt(1 - s.e ** 2) * np.sin(E)
        cw, sw, cO, sO, ci, si = np.cos(w), np.sin(w), np.cos(O), np.sin(O), np.cos(s.i), np.sin(s.i)
        X = (cO * cw - sO * sw * ci) * x + (-cO * sw - sO * cw * ci) * y
        Y = (sO * cw + cO * sw * ci) * x + (-sO * sw + cO * cw * ci) * y
        Z = (sw * si) * x + (cw * si) * y
        return np.stack([X, Y, Z], -1)


def ecef_of(r, t, jd0):
    g = np.radians(gmst_deg(jd0)) + np.radians(360.98564736629) * np.asarray(t) / 86400.0
    c, s_ = np.cos(g), np.sin(g)
    return np.stack([c * r[:, 0] + s_ * r[:, 1], -s_ * r[:, 0] + c * r[:, 1], r[:, 2]], -1)


def geo(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    N = RE / np.sqrt(1 - E2 * np.sin(la) ** 2)
    p = np.array([N * np.cos(la) * np.cos(lo), N * np.cos(la) * np.sin(lo), N * (1 - E2) * np.sin(la)])
    up = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    return p, up


def elev_deg(rs_ecef, site):
    p, up = site
    d = rs_ecef - p
    rng = np.linalg.norm(d, axis=1)
    return np.degrees(np.arcsin(np.clip(d @ up / rng, -1, 1)))


# study definitions (mas.txt section 2); target and station coordinates are the study's, not the task summary's
TARGETS = {'Scarborough': (15.18, 117.76), 'Pag-asa': (11.05, 114.28), 'Ayungin': (9.73, 115.87)}
PHILSA = {'QuezonCity': (14.650, 121.064), 'Iloilo': (10.720, 122.562), 'Davao': (7.070, 125.610)}
SVALBARD = {'Svalbard': (78.231, 15.389)}
ACCESS_EL = 45.0
GS_EL = 10.0
ISL_RNG = 1500.0


def intervals(mask, t):
    m = np.concatenate([[0], mask.astype(np.int8), [0]])
    d = np.diff(m)
    s = np.where(d == 1)[0]
    e = np.where(d == -1)[0] - 1
    return [(t[a], t[b]) for a, b in zip(s, e)]


def isl_mask(ra, rb):
    d = rb - ra
    L = np.linalg.norm(d, axis=1)
    u = d / L[:, None]
    tpar = np.clip(-(ra * u).sum(1), 0, L)
    closest = np.linalg.norm(ra + u * tpar[:, None], axis=1)
    return (L <= ISL_RNG) & (closest >= GRAZE), L


def build(kind, jd0, M0, ring_off=0.0):
    raan = raan_for_ltan(jd0)
    sats = {}
    for k in range(3):
        sats['P%d' % k] = Sat(500, 97.40, raan, M0 + 120 * k)
    if kind == 'baseline':
        for k in range(6):
            sats['A%d' % k] = Sat(750, 98.39, raan, M0 + ring_off + 60 * k)
    else:
        for k in range(3):
            sats['A%d' % k] = Sat(500, 97.40, raan, M0 + 120 * k - 6.0)  # companion of Pk, 6 deg behind
    return sats


def run(kind, date, M0, ring_off=0.0, days=10, obs_days=7, stations='both'):
    jd0 = jd_of(date)
    sats = build(kind, jd0, M0, ring_off)
    T = days * 86400.0
    t5 = np.arange(0, T + 1, 5.0)
    t30 = np.arange(0, T + 1, 30.0)
    t60 = np.arange(0, T + 1, 60.0)
    P = [k for k in sats if k[0] == 'P']
    A = [k for k in sats if k[0] == 'A']
    obs = []
    for p in P:
        re = ecef_of(sats[p].eci(t5), t5, jd0)
        for tn, (la, lo) in TARGETS.items():
            m = elev_deg(re, geo(la, lo)) >= ACCESS_EL
            for (a, b) in intervals(m, t5):
                if a > 0 and b < T and b <= obs_days * 86400:
                    obs.append((b, p, tn))
    obs.sort()
    isl = {}
    eci60 = {k: sats[k].eci(t60) for k in sats}
    for p in P:
        for a in A:
            m, _ = isl_mask(eci60[p], eci60[a])
            isl[(p, a)] = (m, intervals(m, t60))
    gsm = {}
    phil = {}
    for a in A:
        re = ecef_of(sats[a].eci(t30), t30, jd0)
        mp = np.zeros(len(t30), bool)
        for n, (la, lo) in PHILSA.items():
            mp |= elev_deg(re, geo(la, lo)) >= GS_EL
        phil[a] = mp
        ms = mp.copy()
        msv = np.zeros(len(t30), bool)
        for n, (la, lo) in SVALBARD.items():
            msv |= elev_deg(re, geo(la, lo)) >= GS_EL
        gsm[a] = {'philsa': (mp, intervals(mp, t30)), 'both': (mp | msv, intervals(mp | msv, t30))}
    return dict(sats=sats, obs=obs, isl=isl, gs=gsm, philmask=phil, t30=t30, t60=t60, P=P, A=A, T=T, jd0=jd0)


def latencies(R, allow=600.0, enc_mode='B', pass_mode='P1', stations='both'):
    """enc_mode B: a link already up at the observation counts, transfer starts at the observation.
    enc_mode A: only encounters that START after the observation.
    pass_mode P1: product delivered at once if the carrier is already in a pass when ready, else at next pass start.
    pass_mode P2: always wait for the start of a pass strictly after the ready time."""
    out = []
    for (to, p, tn) in R['obs']:
        best = None
        for a in R['A']:
            for (s, e) in R['isl'][(p, a)][1]:
                if enc_mode == 'B':
                    if e < to:
                        continue
                    st = max(s, to)
                else:
                    if s <= to:
                        continue
                    st = s
                if best is None or st < best[0]:
                    best = (st, a)
                break
        if best is None:
            out.append(dict(t=to, p=p, tn=tn, lat=np.nan))
            continue
        st, a = best
        ready = st + allow
        deliv = np.nan
        for (s, e) in R['gs'][a][stations][1]:
            if pass_mode == 'P1':
                if e >= ready:
                    deliv = max(s, ready)
                    break
            else:
                if s > ready:
                    deliv = s
                    break
        i = min(int(round(to / 30)), len(R['t30']) - 1)
        out.append(dict(t=to, p=p, tn=tn, lat=deliv - to, wait_enc=st - to, sat=a, philsa_at_obs=bool(R['philmask'][a][i])))
    return out


def enc_stats(R, days=7):
    """per partner: encounters/week over all (partner, AGAP sat) pairs, mean length (min), mean wait to next encounter start (h, 0 inside), fraction in contact"""
    Tw = days * 86400
    res = []
    t = np.arange(0, Tw, 60.0)
    for p in R['P']:
        full = []
        for a in R['A']:
            full += R['isl'][(p, a)][1]
        iv = sorted(x for x in full if x[0] < Tw)
        n = len(iv)
        ml = np.mean([(e - s + 60) / 60 for s, e in iv]) if n else np.nan
        cover = np.zeros(len(t), bool)
        for s, e in iv:
            cover[(t >= s) & (t <= e)] = True
        starts = np.array(sorted(s for s, e in full))
        w = np.zeros(len(t))
        idx = np.searchsorted(starts, t, side='right')
        ok = idx < len(starts)
        w[ok] = starts[idx[ok]] - t[ok]
        w[cover] = 0
        res.append((n, ml, w.mean() / 3600, cover.mean()))
    return res


EDGES = (15, 30, 60, 180, 360, 720)


def shares(lat):
    l = np.array([x for x in lat if np.isfinite(x)])
    return {e: float((l <= e * 60).mean()) for e in EDGES} if len(l) else {}
