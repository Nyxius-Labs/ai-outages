"""Rigor-audit checks of the confirmation result (added 2026-12-07, after all results were seen; NOT part of the plan).

Confirmation sample (frozen cohorts, 15 Oct 2025 - 15 Aug 2026), outcome = heavy users' log pushes per member minus
non-AI developers'. Writes output/results_audit.md and output/tex/numbers_audit.tex.

1. Confidence intervals for the registered effect (lags 0+1): Newey-West (24 and 168 lags), clustered by ISO week,
   and by inverting the registered permutation test over a constant additive effect.
2. Event-time model with hours -3..+4: effect before the posted start, in the incident hour and the next, catch-up
   (+2..+4), each with permutation p and HAC/cluster CIs; and a long model, hours -3..+24, catch-up +2..+24.
3. Sensitivity: window ending 31 Jul 2026 (GH Archive coverage falls in early August, inside the window);
   hour-of-week x calendar-month fixed effects; sub-periods; joint re-dating of all incidents by one common week shift.
4. 2025 tagged commits: catch-up over hours +2..+4 with CIs.
Permutation draws use the registered scheme (same weekday and hour in a random other week; incidents landing outside
the window dropped) with their own fixed seed, 1,000 draws.
"""
import os
os.environ.setdefault("AO_START", "2025-10-15")
os.environ.setdefault("AO_END", "2026-08-16")
import pathlib
import numpy as np
import pandas as pd
import statsmodels.api as sm
import analyze_full as F
import permutation as P

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
(OUT / "tex").mkdir(exist_ok=True)
NDRAW = int(os.environ.get("AO_NDRAW", 1000))
SEED = 20261207


def conf_panel():
    """Same construction as confirm.py (heavy-user gap etc.), bad hours dropped."""
    g = pd.read_csv(ROOT / "data/derived/cohort_hour_panel.csv", parse_dates=["ts"])
    g = F.in_window(g)
    g["ppm"] = g.pushes / g.members
    g["apm"] = g.active / g.members
    w = g.pivot(index="ts", columns="group", values="ppm").reset_index()
    a = g.pivot(index="ts", columns="group", values="apm").reset_index()
    w["act_gap"] = (np.log(a.claude_heavy) - np.log(a.control)).values
    _, bad = F.drop_bad_hours(F.hourly_series(keep_bad=True))
    w = w[~w.ts.isin(bad)].reset_index(drop=True)
    w["gap"] = np.log(w.claude_heavy) - np.log(w.control)
    w["date"] = w.ts.dt.strftime("%Y-%m-%d")
    w["how"] = w.ts.dt.day_of_week * 24 + w.ts.dt.hour
    w["week"] = w.ts.dt.strftime("%G-%V")
    w["month"] = w.ts.dt.strftime("%Y-%m")
    return w


def fwl(df, cols, fe):
    return P.residualize(pd.concat([df[cols].reset_index(drop=True), df[list(fe)].reset_index(drop=True)], axis=1),
                         cols, fe=fe).values


class Model:
    """y on exposure lags (and optional extra controls), FE partialled out once; statistics are sums of lag coefs."""

    def __init__(self, df, ycol, lags, fe=("date", "how"), ctrl=None, onset=False):
        self.df = df.reset_index(drop=True)
        self.onset = onset
        self.lags, self.fe = list(lags), fe
        cols = [ycol] + ([ctrl] if ctrl else [])
        R = fwl(self.df, cols, fe)
        self.y = R[:, 0]
        self.c = R[:, 1:] if ctrl else None

    def design(self, sub):
        L = onset_matrix(self.df.ts, sub, self.lags) if self.onset else P.lag_matrix(self.df.ts, sub, self.lags)
        Lr = fwl(pd.concat([pd.DataFrame(L, columns=[f"l{i}" for i in range(L.shape[1])]), self.df[list(self.fe)]], axis=1),
                 [f"l{i}" for i in range(L.shape[1])], self.fe)
        return Lr if self.c is None else np.column_stack([Lr, self.c])

    def coefs(self, sub, Y=None):
        X = self.design(sub)
        Y = self.y[:, None] if Y is None else Y
        return np.linalg.lstsq(X, Y, rcond=None)[0][:len(self.lags)]

    def ses(self, sub, picks):
        """Sum of picked coefficients with HAC(24), HAC(168) and week-clustered SEs."""
        X = self.design(sub)
        out = {}
        for name, kw in [("nw24", dict(cov_type="HAC", cov_kwds={"maxlags": 24})),
                         ("nw168", dict(cov_type="HAC", cov_kwds={"maxlags": 168})),
                         ("week", dict(cov_type="cluster", cov_kwds={"groups": pd.factorize(self.df.week)[0]})),
                         ("week7", dict(cov_type="cluster", cov_kwds={"groups": ((self.df.ts - self.df.ts.min()).dt.days // 7).values}))]:
            m = sm.OLS(self.y, X).fit(**kw)
            res = {}
            for lab, pick in picks.items():
                r = np.zeros(X.shape[1]); r[[self.lags.index(k) for k in pick]] = 1
                res[lab] = (float(r @ m.params), float(np.sqrt(r @ m.cov_params() @ r)))
            out[name] = res
        return out


def onset_matrix(ts, sub, ks):
    """Event-time dummies: column k = 1 if some incident in `sub` was posted (started) in hour h-k."""
    h = pd.Series(0.0, index=pd.DatetimeIndex(ts))
    st = sub.start.dt.floor("h")
    full = pd.Series(1.0, index=pd.DatetimeIndex(st.unique()))
    cols = []
    for k in ks:
        cols.append(full.reindex(pd.DatetimeIndex(ts) - pd.Timedelta(hours=k)).fillna(0).values)
    return np.column_stack(cols)


def redate(sub, ts, rng, common=False, k=None):
    nweeks = int((ts.max() - ts.min()).days // 7)
    weeks = np.array([x for x in range(-nweeks, nweeks + 1) if x != 0])
    wk = np.full(len(sub), k) if k is not None else (np.full(len(sub), rng.choice(weeks)) if common
                                                     else rng.choice(weeks, len(sub)))
    p = sub.copy(); sh = pd.to_timedelta(wk * 7, unit="D")
    p["start"] = p.start + sh; p["end"] = p.end + sh
    return p[(p.start >= ts.min()) & (p.end <= ts.max())]


def _chunk(args):
    model, sub, Y, seed, n = args
    rng = np.random.default_rng(seed)
    return [model.coefs(redate(sub, model.df.ts, rng), Y) for _ in range(n)]


NWORK = int(os.environ.get("AO_WORKERS", 4))
NCHUNK = 10


def perm(model, sub, picks, n=NDRAW, extra=None, seed=SEED):
    """Placebo draws of each picked sum (and of the same sums for extra outcome columns, for test inversion).
    Draws are split into NCHUNK fixed chunks with seeds (seed, chunk), so results do not depend on the number of workers."""
    from concurrent.futures import ProcessPoolExecutor
    Y = model.y[:, None] if extra is None else np.column_stack([model.y, extra])
    act = model.coefs(sub, Y)
    sizes = [n // NCHUNK + (i < n % NCHUNK) for i in range(NCHUNK)]   # fixed chunks: draws do not depend on NWORK
    with ProcessPoolExecutor(NWORK) as ex:
        parts = list(ex.map(_chunk, [(model, sub, Y, [int(x) for x in np.atleast_1d(seed)] + [i], s) for i, s in enumerate(sizes)]))
    draws = np.array([b for part in parts for b in part])   # n x nlags x ncols
    res = {}
    for lab, pick in picks.items():
        ix = [model.lags.index(k) for k in pick]
        res[lab] = (act[ix].sum(axis=0), draws[:, ix, :].sum(axis=1))
    return res


def pval(a, d):
    return float(np.mean(np.abs(d) >= abs(a)))


def ci(e, se):
    return f"[{100*(e-1.96*se):+.1f}, {100*(e+1.96*se):+.1f}]"


M = {}


def main():
    w = conf_panel()
    inc = F.incidents()
    sub = P.treated(inc)
    L = ["# Rigor-audit checks of the confirmation result (added 2026-12-07; not part of the plan)", "",
         f"Heavy users' gap, {len(w)} hours, {len(sub)} incidents. Effects in log points x100. Permutation: registered "
         f"re-dating scheme, {NDRAW} draws, seed {SEED}.", ""]

    # 1. CIs for the registered effect
    m01 = Model(w, "gap", (0, 1))
    d0 = P.lag_matrix(m01.df.ts, sub, (0,))[:, 0]
    d0r = fwl(pd.concat([pd.DataFrame({"d0": d0}), m01.df[["date", "how"]]], axis=1), ["d0"], ("date", "how"))[:, 0]
    pr = perm(m01, sub, {"s": (0, 1)}, extra=d0r)
    a, dr = pr["s"]
    a_y, d_y, d_d = a[0], dr[:, 0], dr[:, 1]
    se = m01.ses(sub, {"s": (0, 1)})
    grid = np.arange(-0.40, 0.20, 0.0025)
    acc = [g for g in grid if np.mean(np.abs(d_y - g * d_d) >= abs(a_y - g)) > 0.05]
    inv = (min(acc), max(acc)) if acc else (np.nan, np.nan)
    M.update(auEff=f"{100*a_y:.1f}", auP=f"{pval(a_y, d_y):.3f}",
             auNWlo=f"{100*(a_y-1.96*se['nw24']['s'][1]):.1f}", auNWhi=f"{100*(a_y+1.96*se['nw24']['s'][1]):.1f}",
             auWklo=f"{100*(a_y-1.96*se['week']['s'][1]):.1f}", auWkhi=f"{100*(a_y+1.96*se['week']['s'][1]):.1f}",
             auInvlo=f"{100*inv[0]:.1f}", auInvhi=f"{100*inv[1]:.1f}",
             auPct=f"{100*(np.exp(a_y)-1):.1f}", auEffAbs=f"{abs(100*a_y):.1f}",
             auPctAbs=f"{abs(100*(np.exp(a_y)-1)):.1f}",
             auNWWlo=f"{100*(a_y-1.96*se['nw168']['s'][1]):.1f}", auNWWhi=f"{100*(a_y+1.96*se['nw168']['s'][1]):.1f}",
             auCLlo=f"{100*(a_y-1.96*se['week']['s'][1]):.1f}", auCLhi=f"{100*(a_y+1.96*se['week']['s'][1]):.1f}",
             auCLBlo=f"{100*(a_y-1.96*se['week7']['s'][1]):.1f}", auCLBhi=f"{100*(a_y+1.96*se['week7']['s'][1]):.1f}")
    L += ["## 1. Registered effect (lags 0+1) with confidence intervals", "",
          "| Method | Effect | SE | 95% CI |", "|---|---|---|---|",
          f"| Permutation (this seed) | {100*a_y:+.1f} | p = {pval(a_y, d_y):.3f} | inverted test: [{100*inv[0]:+.1f}, {100*inv[1]:+.1f}] |"]
    for k, lab in [("nw24", "Newey-West, 24 lags"), ("nw168", "Newey-West, 168 lags"), ("week", "Clustered by ISO week (Mon-Sun)"),
                   ("week7", "Clustered by 7-day blocks from the window start (Wed-Tue)")]:
        e, s = se[k]["s"]
        L.append(f"| {lab} | {100*e:+.1f} | {100*s:.1f} | {ci(e, s)} |")
    L += ["", "Week-clustered SEs depend on where the weeks start (44 clusters); the Newey-West and permutation intervals do not.",
          f"In percent: exp({a_y:.3f}) - 1 = {100*(np.exp(a_y)-1):.1f}%. The inverted permutation interval assumes a "
          "constant additive effect placed in the incident hour.", ""]

    # 2. Event-time models
    L += ["## 2. Before, during and after the posted start", "",
          "| Model | Sum | Effect | Perm. p | 95% CI (NW 24) | 95% CI (week clusters) |", "|---|---|---|---|---|---|"]
    for lags, picks, tag in [((-3, -2, -1, 0, 1, 2, 3, 4), {"pre": (-3, -2, -1), "s01": (0, 1), "post": (2, 3, 4),
                                                             "tot": tuple(range(-3, 5))}, "Hours -3..+4"),
                             (tuple(range(-3, 25)), {"s01": (0, 1), "post": tuple(range(2, 25)),
                                                     "tot0": tuple(range(0, 25))}, "Hours -3..+24")]:
        m = Model(w, "gap", lags)
        pr = perm(m, sub, picks)
        se = m.ses(sub, picks)
        names = {"pre": "hours -3..-1", "s01": "hours 0..+1", "post": f"hours +2..+{max(lags)}",
                 "tot": "hours -3..+4", "tot0": "hours 0..+24"}
        for lab in picks:
            e = pr[lab][0][0]; d = pr[lab][1][:, 0]
            L.append(f"| {tag} | {names[lab]} | {100*e:+.1f} | {pval(e, d):.3f} | {ci(*se['nw24'][lab])} | "
                     f"{ci(*se['week'][lab])} |")
            key = ("Ev" if max(lags) == 4 else "Long") + {"pre": "Pre", "s01": "Main", "post": "Post", "tot": "Tot",
                                                         "tot0": "TotZero"}[lab]
            e2, s2 = se["nw24"][lab]
            M.update({f"au{key}": f"{100*e:.1f}", f"au{key}P": f"{pval(e, d):.3f}",
                      f"au{key}Lo": f"{100*(e2-1.96*s2):.1f}", f"au{key}Hi": f"{100*(e2+1.96*s2):.1f}"})
    L.append("")
    cap1 = sub.copy(); cap1["end"] = np.minimum(cap1.end, cap1.start + pd.Timedelta(hours=1))
    m = Model(w, "gap", (-3, -2, -1, 0, 1, 2, 3, 4))
    pk = {"pre": (-3, -2, -1), "s01": (0, 1)}
    pr = perm(m, cap1, pk); se = m.ses(cap1, pk)
    L += ["### Exposure model, hours -3..+4, every incident capped at 1 hour", "",
          "| Sum | Effect | Perm. p | 95% CI (NW 24) |", "|---|---|---|---|"]
    for lab, nm, key in [("pre", "hours -3..-1", "CapPre"), ("s01", "hours 0..+1", "CapMain")]:
        e = pr[lab][0][0]; d = pr[lab][1][:, 0]
        L.append(f"| {nm} | {100*e:+.1f} | {pval(e, d):.3f} | {ci(*se['nw24'][lab])} |")
        e2, s2 = se["nw24"][lab]
        M.update({f"au{key}": f"{100*e:.1f}", f"au{key}P": f"{pval(e, d):.3f}",
                  f"au{key}Lo": f"{100*(e2-1.96*s2):.1f}", f"au{key}Hi": f"{100*(e2+1.96*s2):.1f}"})
    L.append("")
    L += ["### Event-time dummies (hour of the posted start), hours -6..+24", "",
          "Regressor k = 1 if a treated incident was posted in hour h-k; long incidents count once, at their start.", "",
          "| Sum | Effect | Perm. p | 95% CI (NW 24) | 95% CI (week clusters) |", "|---|---|---|---|---|"]
    picks = {"pre": tuple(range(-6, 0)), "pre3": (-3, -2, -1), "s01": (0, 1), "post": (2, 3, 4), "post24": tuple(range(2, 25))}
    m = Model(w, "gap", tuple(range(-6, 25)), onset=True)
    pr = perm(m, sub, picks); se = m.ses(sub, picks)
    for lab, nm, key in [("pre", "hours -6..-1", "Pre"), ("pre3", "hours -3..-1", "PreThree"), ("s01", "hours 0..+1", "Main"), ("post", "hours +2..+4", "Post"),
                         ("post24", "hours +2..+24", "PostLong")]:
        e = pr[lab][0][0]; d = pr[lab][1][:, 0]
        L.append(f"| {nm} | {100*e:+.1f} | {pval(e, d):.3f} | {ci(*se['nw24'][lab])} | {ci(*se['week'][lab])} |")
        e2, s2 = se["nw24"][lab]
        M.update({f"auOn{key}": f"{100*e:.1f}", f"auOn{key}P": f"{pval(e, d):.3f}",
                  f"auOn{key}Lo": f"{100*(e2-1.96*s2):.1f}", f"auOn{key}Hi": f"{100*(e2+1.96*s2):.1f}"})
    L.append("")

    # 3. Sensitivity of the registered statistic
    L += ["## 3. Sensitivity of the registered statistic (lags 0+1)", "",
          "| Variant | Incidents | Effect | Perm. p | 95% CI (NW 24) |", "|---|---|---|---|---|"]

    def variant(lab, key, df, sub_, fe=("date", "how")):
        m = Model(df, "gap", (0, 1), fe=fe)
        pr = perm(m, sub_, {"s": (0, 1)})
        e = pr["s"][0][0]; d = pr["s"][1][:, 0]
        s = m.ses(sub_, {"s": (0, 1)})["nw24"]["s"][1]
        n_in = int(((sub_.start >= df.ts.min()) & (sub_.end <= df.ts.max() + pd.Timedelta(hours=1))).sum())
        L.append(f"| {lab} | {n_in} | {100*e:+.1f} | {pval(e, d):.3f} | {ci(e, s)} |")
        M.update({f"au{key}": f"{100*e:.1f}", f"au{key}P": f"{pval(e, d):.3f}", f"au{key}N": str(n_in)})

    end = pd.Timestamp("2026-08-01", tz="UTC")
    variant("Window ends 31 Jul 2026", "Jul", w[w.ts < end], sub[sub.end < end])
    end6 = pd.Timestamp("2026-07-01", tz="UTC")
    variant("Window ends 30 Jun 2026", "Jun", w[w.ts < end6], sub[sub.end < end6])
    wa = w.copy(); wa["gap"] = wa.act_gap
    variant("Outcome: share of members who push (each account counts once)", "Active", wa, sub)
    variant("Drop incidents longer than 6 hours", "Short", w, sub[sub.hours <= 6])
    capped = sub.copy(); capped["end"] = np.minimum(capped.end, capped.start + pd.Timedelta(hours=3))
    variant("Incident length capped at 3 hours", "Cap", w, capped)
    wm = w.copy(); wm["how"] = wm.how.astype(str) + "_" + wm.month
    variant("Hour-of-week x month fixed effects", "HowMonth", wm, sub)
    for lab, key, a_, b_ in [("Oct 2025 - Feb 2026", "PerA", "2025-10-01", "2026-03-01"),
                             ("Mar - May 2026", "PerB", "2026-03-01", "2026-06-01"),
                             ("Jun - Aug 2026", "PerC", "2026-06-01", "2026-09-01")]:
        lo_, hi_ = pd.Timestamp(a_, tz="UTC"), pd.Timestamp(b_, tz="UTC")
        variant(lab, key, w[(w.ts >= lo_) & (w.ts < hi_)], sub[(sub.start >= lo_) & (sub.end < hi_)])
    # joint re-dating: every incident moved by the same number of weeks (keeps their clustering); all shifts that
    # keep at least half of the incidents in the window
    nweeks = int((w.ts.max() - w.ts.min()).days // 7)
    vals = []
    for k in range(-nweeks, nweeks + 1):
        if k == 0:
            continue
        p_ = redate(sub, m01.df.ts, None, k=k)
        if len(p_) >= len(sub) / 2:
            vals.append(m01.coefs(p_).sum())
    vals = np.array(vals)
    M.update(auJointN=str(len(vals)), auJointMax=f"{100*np.abs(vals).max():.1f}",
             auJointP=f"{(1 + np.sum(np.abs(vals) >= abs(a_y))) / (1 + len(vals)):.3f}")
    L += ["", f"Joint re-dating (all incidents moved by the same week offset, {len(vals)} offsets keeping at least half "
          f"of them in the window): largest |placebo| = {100*np.abs(vals).max():.1f}; "
          f"p = (1 + #|placebo| >= |actual|)/(1 + {len(vals)}) = {M['auJointP']}.", ""]

    # 4. 2025 tagged commits: catch-up
    os.environ["AO_START"], os.environ["AO_END"] = "2025-06-01", "2025-10-01"
    import importlib
    importlib.reload(F); importlib.reload(P)
    s = F.hourly_series()
    s["date"] = s.ts.dt.strftime("%Y-%m-%d"); s["how"] = s.ts.dt.day_of_week * 24 + s.ts.dt.hour
    s["week"] = s.ts.dt.strftime("%G-%V")
    s["y"] = np.log1p(s.claude); s["l_listed"] = np.log1p(s.listed)
    inc25 = F.incidents(); sub25 = P.treated(inc25)
    picks = {"s01": (0, 1), "post": (2, 3, 4), "pre": (-3, -2, -1)}
    m = Model(s, "y", (-3, -2, -1, 0, 1, 2, 3, 4), ctrl="l_listed")
    pr = perm(m, sub25, picks); se = m.ses(sub25, picks)
    L += ["## 4. 2025 Claude-tagged commits (Jun-Sep 2025), hours -3..+4 in the model", "",
          "| Sum | Effect | Perm. p | 95% CI (NW 24) |", "|---|---|---|---|"]
    for lab, nm in [("pre", "hours -3..-1"), ("s01", "hours 0..+1"), ("post", "hours +2..+4")]:
        e = pr[lab][0][0]; d = pr[lab][1][:, 0]
        L.append(f"| {nm} | {100*e:+.1f} | {pval(e, d):.3f} | {ci(*se['nw24'][lab])} |")
        e2, s2 = se["nw24"][lab]
        k_ = {"pre": "Pre", "s01": "Main", "post": "Post"}[lab]
        M.update({f"auT{k_}": f"{100*e:.1f}", f"auT{k_}P": f"{pval(e, d):.3f}",
                  f"auT{k_}Lo": f"{100*(e2-1.96*s2):.1f}", f"auT{k_}Hi": f"{100*(e2+1.96*s2):.1f}"})
    (OUT / "results_audit.md").write_text("\n".join(L) + "\n")
    (OUT / "tex/numbers_audit.tex").write_text(
        "% Auto-generated by code/audit_checks.py (rigor audit, 2026-12-07). Do not edit by hand.\n" +
        "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
    print("\n".join(L))


if __name__ == "__main__":
    main()
