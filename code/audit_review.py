"""Outside-review checks (2026-12-07, after all results were seen; NOT part of the plan except section 1).

Confirmation sample (frozen cohorts, 15 Oct 2025 - 15 Aug 2026) unless stated. Effects are sums of coefficients,
log points x100. Every row has a permutation p (registered re-dating scheme: each incident moved to the same weekday
and hour of a random other week; incidents landing outside the window dropped; 1,000 draws, own seeds) and a 95%
interval from inverting that test: the set of constant additive total effects theta, spread evenly over the summed
hours, that the test does not reject at 5% (y - theta * mean_k D_k re-tested with the same draws). The interval
assumes a constant effect and exchangeable re-dated incidents; it does not fix the over-dispersion found when
incidents are moved by hours (audit_round3.py).

Sections
 1. Every registered test (docs/confirmation_plan.md), with Holm p for the three-group family.
 2. Hours before the posted start: re-timing to the earliest linked incident, dropping incidents near Anthropic
    releases, the AWS us-east-1 outage of 20 Oct 2025, pre-start sums for the placebo incidents, the claude.ai
    placebo without six model-wide incidents.
 3. The registered model over hours -24..+24 (main figure), coefficient by coefficient.
 4. Permutation intervals for the post-hoc rows reported in the paper and abstract.
 5. Who drops: heavy vs light directly, intensity tiers, own working hours, flagged automated accounts, cohort drift.
 6. Bookkeeping: lag-0 and lag-1 split, percent conversions, the two +3.1 estimates, the 330 hour shifts.
 7. Inverted intervals for the remaining rows of the paper's Table audit; start times of incidents by time of day.
Writes output/results_review.md, output/review_event_wide.csv, output/tex/numbers_review.tex,
output/tex/tab_registered.tex (paper/tab_review.tex is written by hand from the macros).
"""
import os
os.environ["AO_START"], os.environ["AO_END"] = "2025-10-15", "2026-08-16"
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")      # workers run in parallel; avoid oversubscribing BLAS threads
import importlib
import json
import pathlib
import re
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import analyze_full as F
import permutation as P
import audit_checks as A
import build_cohort as B

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
NDRAW = int(os.environ.get("AO_NDRAW", 1000))
NWORK = int(os.environ.get("AO_WORKERS", 10))
NCHUNK = 10
SEED = 20261209
M = {}
H1 = pd.Timedelta(hours=1)


# ----------------------------------------------------------------------------------------------------------------
# Model: exact projection on date and hour-of-week dummies (same as audit_round3.QRModel), optional control column
# ----------------------------------------------------------------------------------------------------------------
class XModel:
    def __init__(self, df, ycol, lags, onset=False, ctrl=None, fe=("date", "how")):
        self.df = df.reset_index(drop=True)
        self.lags, self.onset = list(lags), onset
        D = np.column_stack([pd.get_dummies(self.df[fe[0]]).values] +
                            [pd.get_dummies(self.df[f]).values[:, 1:] for f in fe[1:]]).astype(float)
        U, sv, _ = np.linalg.svd(D, full_matrices=False)
        self.Q = U[:, sv > sv[0] * 1e-10]
        self.y = self.R(self.df[ycol].values.astype(float))
        self.c = self.R(self.df[ctrl].values.astype(float))[:, None] if ctrl else None

    def R(self, X):
        return X - self.Q @ (self.Q.T @ X)

    def raw(self, sub, ks):
        return A.onset_matrix(self.df.ts, sub, ks) if self.onset else P.lag_matrix(self.df.ts, sub, ks)

    def design(self, sub):
        X = self.R(self.raw(sub, self.lags))
        return X if self.c is None else np.column_stack([X, self.c])

    def coefs(self, sub, Y):
        return np.linalg.lstsq(self.design(sub), Y, rcond=None)[0][:len(self.lags)]


def _chunk(args):
    model, sub, Y, seed, n = args
    rng = np.random.default_rng(seed)
    return [model.coefs(A.redate(sub, model.df.ts, rng), Y) for _ in range(n)]


def weights(model, pk):
    """A pick is a tuple of lags (their coefficients are summed) or a dict {lag: weight} (a contrast)."""
    w = np.zeros(len(model.lags))
    for k, v in (pk.items() if isinstance(pk, dict) else ((k, 1.0) for k in pk)):
        w[model.lags.index(k)] = v
    return w


def run(model, sub, picks, seed, n=NDRAW):
    """For each pick: estimate, permutation p, inverted 95% interval, placebo 2.5/97.5 range.
    Inversion: under the null, a constant total effect theta is spread evenly over the hours with positive weight
    (the summed hours), i.e. y - theta * mean_k D_k is re-tested with the same draws."""
    cols = [model.y]
    W = [weights(model, pk) for pk in picks.values()]
    for w_ in W:
        ks = [model.lags[i] for i in np.flatnonzero(w_ > 0)]
        cols.append(model.R(model.raw(sub, tuple(ks)).mean(axis=1)))
    Y = np.column_stack(cols)
    act = model.coefs(sub, Y)                                   # nlags x ncols
    sizes = [n // NCHUNK + (i < n % NCHUNK) for i in range(NCHUNK)]
    with ProcessPoolExecutor(NWORK) as ex:
        parts = list(ex.map(_chunk, [(model, sub, Y, [int(seed), i], s) for i, s in enumerate(sizes)]))
    draws = np.array([b for part in parts for b in part])      # n x nlags x ncols
    res = {}
    for j, (lab, w_) in enumerate(zip(picks, W)):
        a_y, d_y = w_ @ act[:, 0], draws[:, :, 0] @ w_
        a_x, d_x = w_ @ act[:, j + 1], draws[:, :, j + 1] @ w_
        res[lab] = dict(e=a_y, p=float(np.mean(np.abs(d_y) >= abs(a_y))), ci=invert(a_y, d_y, a_x, d_x),
                        band=tuple(np.percentile(d_y, [2.5, 97.5])), draws=d_y)
    return res


def invert(a_y, d_y, a_x, d_x, step=0.001):
    """Grid on multiples of `step`, so that zero is always a grid point."""
    grid = np.round(np.arange(np.floor((a_y - 1.5) / step), np.ceil((a_y + 1.5) / step) + 1) * step, 6)
    acc = np.array([np.mean(np.abs(d_y - g * d_x) >= abs(a_y - g * a_x)) > 0.05 for g in grid])
    if not acc.any():
        return (np.nan, np.nan)
    lo, hi = grid[acc].min(), grid[acc].max()
    open_lo, open_hi = acc[0], acc[-1]
    return (-np.inf if open_lo else lo, np.inf if open_hi else hi)


def holm(ps):
    order = np.argsort(ps); m = len(ps); adj = np.empty(m); run_ = 0.0
    for r, i in enumerate(order):
        run_ = max(run_, min(1.0, (m - r) * ps[i])); adj[i] = run_
    return adj


f1 = lambda x: f"{100*x:+.1f}"
def fci(c):
    lo = "-inf" if not np.isfinite(c[0]) else f"{100*c[0]:+.1f}"
    hi = "+inf" if not np.isfinite(c[1]) else f"{100*c[1]:+.1f}"
    return f"[{lo}, {hi}]"


def tci(c):
    lo = r"-\infty" if not np.isfinite(c[0]) else f"{100*c[0]:.1f}"
    hi = r"+\infty" if not np.isfinite(c[1]) else f"{100*c[1]:.1f}"
    return lo, hi


def put(key, r, pfx="rv"):
    lo, hi = tci(r["ci"])
    M.update({f"{pfx}{key}": f"{100*r['e']:.1f}", f"{pfx}{key}Abs": f"{abs(100*r['e']):.1f}", f"{pfx}{key}P": f"{r['p']:.3f}",
              f"{pfx}{key}Lo": lo, f"{pfx}{key}Hi": hi})


# ----------------------------------------------------------------------------------------------------------------
# Panels
# ----------------------------------------------------------------------------------------------------------------
def finish(w):
    _, bad = F.drop_bad_hours(F.hourly_series(keep_bad=True))
    w = w[~w.ts.isin(bad)].reset_index(drop=True)
    w["date"] = w.ts.dt.strftime("%Y-%m-%d"); w["how"] = w.ts.dt.day_of_week * 24 + w.ts.dt.hour
    return w


def conf_panel():
    g = F.in_window(pd.read_csv(ROOT / "data/derived/cohort_hour_panel.csv", parse_dates=["ts"]))
    cu = (g[g.group.isin(["claude_heavy", "claude_light"])].groupby("ts")[["members", "active", "pushes"]].sum()
          .reset_index().assign(group="claude_user"))
    g = pd.concat([g, cu], ignore_index=True)
    g["ppm"] = g.pushes / g.members; g["apm"] = g.active / g.members
    w = g.pivot(index="ts", columns="group", values="ppm")
    a = g.pivot(index="ts", columns="group", values="apm")
    cap = F.in_window(pd.read_csv(ROOT / "data/derived/cohort_hour_panel_capped.csv", parse_dates=["ts"]))
    cap["ppm"] = cap.pushes_capped / cap.members
    c = cap.pivot(index="ts", columns="group", values="ppm")
    d = pd.DataFrame({"ts": w.index})
    for grp in ["claude_heavy", "claude_light", "claude_user", "other_ai"]:
        d[f"gap_{grp}"] = (np.log(w[grp]) - np.log(w["control"])).values
    d["gap"] = d.gap_claude_heavy
    d["heavy_light"] = (np.log(w["claude_heavy"]) - np.log(w["claude_light"])).values
    d["act_gap"] = (np.log(a["claude_heavy"]) - np.log(a["control"])).values
    d["cap_gap"] = (np.log(c["claude_heavy"].reindex(w.index)) - np.log(c["control"].reindex(w.index))).values
    d["ppm_control"] = w["control"].values
    d["ppm_heavy"] = w["claude_heavy"].values
    return finish(d)


def actor_data():
    cl = pd.read_csv(ROOT / "data/derived/actor_class.csv")
    pu = pd.read_csv(ROOT / "data/derived/actor_pushes.csv.gz", parse_dates=["ts"])
    pu["ts"] = pd.to_datetime(pu.ts, utc=True)
    return cl, pu


def subgroup_gap(w, pu, members_of, name):
    """Add gap for a subset of accounts: members_of = Series actor -> bool, or a function of (ts hour of day)."""
    keep = set(members_of[members_of].index)
    s = pu[pu.actor.isin(keep)].groupby("ts").pushes.sum()
    ppm = s.reindex(w.ts).fillna(0).values / len(keep)
    w[name] = np.log(np.where(ppm > 0, ppm, np.nan)) - np.log(w.ppm_control.values)
    return len(keep), int(np.sum(~np.isfinite(w[name])))


# ----------------------------------------------------------------------------------------------------------------
# Incident sets
# ----------------------------------------------------------------------------------------------------------------
def retime(sub, inc, gap_h=1.0, look_h=6.0, onset=None):
    """Move each start to the earliest start of a chain of incidents (any impact, any component) that are open at,
    or ended at most gap_h hours before, the current start and began at most look_h hours before the posted start.
    onset: optional Series code -> stated onset time from the incident text (earlier of the two is used)."""
    out = sub.copy()
    for i, r in sub.iterrows():
        st, changed = r.start, True
        while changed:
            c = inc[(inc.start < st) & (inc.start >= r.start - look_h * H1) & (inc.end >= st - gap_h * H1)]
            changed = bool(len(c)) and c.start.min() < st
            if changed:
                st = c.start.min()
        if onset is not None and r.code in onset.index:
            st = min(st, onset[r.code])
        out.loc[i, "start"] = st
    return out


def stated_onsets(sub):
    """Same rule as audit_onset.py: earliest UTC clock time in the update texts within 12 h before posting."""
    pat = re.compile(r"(\d{1,2}):(\d{2})\s*(?:UTC|GMT)", re.I)
    res = {}
    for _, r in sub.iterrows():
        i = json.load(open(ROOT / f"data/status/claude_incidents/{r.code}.json"))["incident"]
        txt = " ".join(u["body"] for u in i["incident_updates"])
        st = r.start.tz_convert("UTC"); best = None
        for h, m in pat.findall(txt):
            t = st.normalize() + pd.Timedelta(hours=int(h), minutes=int(m))
            if t > st:
                t -= pd.Timedelta(days=1)
            if 0 <= (st - t) / pd.Timedelta(minutes=1) <= 720:
                best = t if best is None else min(best, t)
        if best is not None:
            res[r.code] = best
    return pd.Series(res, dtype="datetime64[ns, UTC]")


def near_release(sub, kinds):
    rel = pd.read_csv(ROOT / "data/releases/anthropic_releases.csv")
    rel = rel[rel.kind.isin(kinds)]
    days = pd.to_datetime(rel.date).dt.tz_localize("UTC")
    lo, hi = days - pd.Timedelta(hours=48), days + pd.Timedelta(hours=24 + 48)   # 48 h either side of the release date
    m = np.zeros(len(sub), bool)
    for a, b in zip(lo, hi):
        m |= ((sub.start < b) & (sub.end > a)).values
    return m


def main():
    L = ["# Outside-review checks (2026-12-07; section 1 is the registered plan, everything else is post hoc)", "",
         f"Effects: sums of coefficients, log points x100. Permutation: registered re-dating, {NDRAW} draws, seeds "
         f"{SEED}+k. Intervals: inverted permutation test (constant additive effect spread evenly over the summed hours).", ""]
    w = conf_panel()
    inc = F.incidents()
    sub = P.treated(inc)
    app = P.treated(inc, scope="app")
    cop = F.incidents("copilot_incidents").assign(impact="major", code_scope=True)
    k = iter(range(1, 1000))
    nxt = lambda: SEED + next(k)
    std = {"s": (0, 1)}

    # ---------------------------------------------------------------- 1. registered tests
    reg = {}
    for key, col, lags, s_, lab in [
            ("Heavy", "gap_claude_heavy", (0, 1), sub, "Primary: heavy Claude users"),
            ("All", "gap_claude_user", (0, 1), sub, "All Claude users (Holm family)"),
            ("Light", "gap_claude_light", (0, 1), sub, "Light Claude users (Holm family)"),
            ("Other", "gap_other_ai", (0, 1), sub, "Other-AI users, placebo group (Holm family)"),
            ("Catch", "gap", (0, 1, 2, 3), sub, "Catch-up: hours 0..+3 summed"),
            ("Crit", "gap", (0, 1), P.treated(inc, sev=("critical",)), "Critical incidents only"),
            ("Major", "gap", (0, 1), P.treated(inc, sev=("major",)), "Major incidents only"),
            ("App", "gap", (0, 1), app, "Placebo treatment: claude.ai-only incidents"),
            ("Cop", "gap", (0, 1), cop, "Cross-placebo: GitHub Copilot incidents")]:
        m = XModel(w, col, lags)
        r = run(m, s_, {"s": lags}, nxt())["s"]
        reg[key] = (lab, r, len(s_))
        put("R" + key, r)
    # Holm p-values are the registered ones (results_confirmation.md); this run's own p are not adjusted
    regtxt = (OUT / "results_confirmation.md").read_text()

    def regp(label):
        for line in regtxt.splitlines():
            if line.startswith(f"| {label}"):
                return [c.strip() for c in line.strip("|").split("|")]
        return None
    reglabels = {"Heavy": "Heavy Claude users' pushes", "All": "All Claude users", "Light": "Light Claude users",
                 "Other": "Other-AI users", "Catch": "Lags 0-3 summed", "Crit": "Critical only", "Major": "Major only",
                 "App": "Placebo treatment", "Cop": "Cross-placebo"}
    L += ["## 1. Every registered test (docs/confirmation_plan.md)", "",
          "Registered p and effect: output/results_confirmation.md (confirm.py, registered draws). This run: own seeds.",
          "WLS by group size: the plan says it is unnecessary because group sizes are fixed; not run.", "",
          "| Test | Incidents | Effect | Registered p | Holm p | p (this run) | Inverted 95% CI |", "|---|---|---|---|---|---|---|"]
    TR = []
    for x, (lab, r, n) in reg.items():
        rp = regp(reglabels[x])
        rpv = rp[-1] if x not in ("All", "Light", "Other") else rp[-2]
        hol = rp[-1] if x in ("All", "Light", "Other") else ""
        M[f"rvR{x}RegP"] = rpv
        L.append(f"| {lab} | {n} | {f1(r['e'])} | {rpv} | {hol} | {r['p']:.3f} | {fci(r['ci'])} |")
        lo, hi = tci(r["ci"])
        TR.append((lab, n, f"{100*r['e']:.1f}", rpv, hol, lo, hi))
    L.append("")

    # ---------------------------------------------------------------- 2. hours before the posted start
    on = stated_onsets(sub)
    rt1 = retime(sub, inc, 1.0, 6.0, on)
    rt0 = retime(sub, inc, 0.0, 6.0, None)
    n_rt1 = int((rt1.start < sub.start).sum()); n_rt0 = int((rt0.start < sub.start).sum())
    med_rt1 = float(((sub.start - rt1.start) / H1)[rt1.start < sub.start].median())
    rel_m = near_release(sub, ("model_launch",))
    rel_a = near_release(sub, ("model_launch", "access_change"))
    aws_lo, aws_hi = pd.Timestamp("2025-10-20 06:48", tz="UTC"), pd.Timestamp("2025-10-20 21:20", tz="UTC")
    aws_overlap = int(((sub.start < aws_hi) & (sub.end > aws_lo)).sum())
    w_aws = w[w.date != "2025-10-20"].reset_index(drop=True)
    wide6 = app[app.components.fillna("").eq("") & app.name.str.contains("model|Opus|Sonnet|Haiku|Fable", case=False)]
    app5 = app.drop(wide6.index)
    M["rvMedDur"] = f"{sub.hours.median():.1f}"
    M.update(rvRetimeN=str(n_rt1), rvRetimeMed=f"{med_rt1:.1f}", rvRetimeZeroN=str(n_rt0), rvOnsetN=str(len(on)),
             rvRelN=str(int(rel_m.sum())), rvRelAN=str(int(rel_a.sum())), rvRelKeep=str(int((~rel_m).sum())),
             rvRelAKeep=str(int((~rel_a).sum())), rvAwsOverlap=str(aws_overlap), rvAppN=str(len(app)),
             rvAppWideN=str(len(wide6)), rvAppFiveN=str(len(app5)), rvCopN=str(len(cop)),
             rvAwsAppN=str(int(((app.start < aws_hi) & (app.end > aws_lo)).sum())))
    EV = (-3, -2, -1, 0, 1, 2, 3, 4)
    pk = {"pre": (-3, -2, -1), "s": (0, 1), "post": (2, 3, 4)}
    L += ["## 2. Hours before the posted start (exposure model, hours -3..+4)", "",
          f"Re-timing: {n_rt1} of {len(sub)} incidents start earlier when moved to the earliest linked incident (any "
          f"impact or component, open at or ended at most 1 h before, begun at most 6 h before the posted start) or to "
          f"the onset stated in the text ({len(on)} incidents); median move {med_rt1:.1f} h. Overlap-only rule: {n_rt0}.",
          f"Releases: {int(rel_m.sum())} treated incidents overlap the 48 h on either side of a model launch day; "
          f"{int(rel_a.sum())} with the Fable 5 suspension and restoration days added (data/releases/anthropic_releases.csv).",
          f"AWS us-east-1, 20 Oct 2025 06:48-21:20 UTC: {aws_overlap} treated incidents overlap it; the date is dropped below.",
          f"claude.ai-only placebo: {len(app)} incidents, of which {len(wide6)} list no component and name errors across "
          f"models: {', '.join(wide6.start.dt.strftime('%Y-%m-%d'))}.", "",
          "| Incident set | Incidents | Hours -3..-1 | p | 95% CI | Hours 0..+1 | p | 95% CI | Registered model 0..+1 | p | 95% CI |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    TT = []
    for key, lab, df_, s_ in [("Base", "Posted start (as registered)", w, sub),
                              ("Rt", "Re-timed to earliest linked incident or stated onset", w, rt1),
                              ("RtZ", "Re-timed, overlapping incidents only", w, rt0),
                              ("Rel", "Drop incidents within 48 h of a model launch", w, sub[~rel_m]),
                              ("RelA", "... or of the Fable 5 suspension/restoration", w, sub[~rel_a]),
                              ("Aws", "Drop 20 Oct 2025 (AWS us-east-1 outage)", w_aws, sub),
                              ("App", "Placebo: claude.ai-only incidents", w, app),
                              ("AppFive", "Placebo: claude.ai-only, without the six model-wide incidents", w, app5),
                              ("Cop", "Placebo: GitHub Copilot incidents", w, cop)]:
        r = run(XModel(df_, "gap", EV), s_, pk, nxt())
        r2 = run(XModel(df_, "gap", (0, 1)), s_, std, nxt())["s"]
        put("T" + key + "Pre", r["pre"]); put("T" + key + "Main", r["s"]); put("T" + key + "Post", r["post"])
        put("T" + key + "Reg", r2)
        L.append(f"| {lab} | {len(s_)} | {f1(r['pre']['e'])} | {r['pre']['p']:.3f} | {fci(r['pre']['ci'])} | "
                 f"{f1(r['s']['e'])} | {r['s']['p']:.3f} | {fci(r['s']['ci'])} | {f1(r2['e'])} | {r2['p']:.3f} | {fci(r2['ci'])} |")
        TT.append((lab, len(s_), key))
    L.append("")

    # ---------------------------------------------------------------- 3. registered model over hours -24..+24
    KS = tuple(range(-24, 25))
    picks = {f"k{x}": (x,) for x in KS}
    picks.update({"pre24": tuple(range(-24, 0)), "pre3": (-3, -2, -1), "s": (0, 1), "post": tuple(range(2, 25))})
    far = [x for x in KS if abs(x) >= 4]
    picks["cwin"] = {0: 1.0, 1: 1.0, **{x: -2.0 / len(far) for x in far}}           # hours 0,+1 vs the rest of the day
    picks["cpre"] = {0: 1.0, 1: 1.0, **{x: -2.0 / 24 for x in range(-24, 0)}}        # hours 0,+1 vs the day before
    r = run(XModel(w, "gap", KS), sub, picks, nxt())
    pd.DataFrame({"rel_hour": KS, "effect_pct": [100 * r[f"k{x}"]["e"] for x in KS],
                  "placebo_lo_pct": [100 * r[f"k{x}"]["band"][0] for x in KS],
                  "placebo_hi_pct": [100 * r[f"k{x}"]["band"][1] for x in KS],
                  "ci_lo_pct": [100 * r[f"k{x}"]["ci"][0] for x in KS],
                  "ci_hi_pct": [100 * r[f"k{x}"]["ci"][1] for x in KS]}).round(3).to_csv(OUT / "review_event_wide.csv", index=False)
    for x in ("pre24", "pre3", "s", "post", "cwin", "cpre"):
        put("W" + {"pre24": "PreAll", "pre3": "PreThree", "s": "Main", "post": "Post", "cwin": "CWin", "cpre": "CPre"}[x], r[x])
    outside = [x for x in KS if not (r[f"k{x}"]["band"][0] <= r[f"k{x}"]["e"] <= r[f"k{x}"]["band"][1])]
    pre_out = [x for x in outside if x < 0]
    maxpre = max(abs(r[f"k{x}"]["e"]) for x in KS if x < 0)
    M.update(rvWOutN=str(len(outside)), rvWOutPreN=str(len(pre_out)), rvWMaxPre=f"{100*maxpre:.1f}",
             rvWKZero=f"{100*r['k0']['e']:.1f}", rvWKOne=f"{100*r['k1']['e']:.1f}",
             rvWBound=f"{200*maxpre:.1f}")
    L += ["## 3. Registered model with hours -24..+24 (main figure; output/review_event_wide.csv)", "",
          "| Sum | Effect | p | 95% CI |", "|---|---|---|---|"]
    for x, nm in [("pre24", "hours -24..-1"), ("pre3", "hours -3..-1"), ("s", "hours 0..+1"), ("post", "hours +2..+24"),
                  ("cwin", "hours 0..+1 minus 2 x mean of hours with |k| >= 4"), ("cpre", "hours 0..+1 minus 2 x mean of hours -24..-1")]:
        L.append(f"| {nm} | {f1(r[x]['e'])} | {r[x]['p']:.3f} | {fci(r[x]['ci'])} |")
    L += ["", f"Coefficients outside their own placebo 2.5-97.5 range: {len(outside)} of {len(KS)} (expected about "
          f"{0.05*len(KS):.1f}); hours {outside}. Hour 0: {f1(r['k0']['e'])}, hour +1: {f1(r['k1']['e'])}.",
          f"Largest |coefficient| before the start: {100*maxpre:.1f}. If each of hours 0 and +1 could be biased by as "
          f"much as that (a crude relative-magnitudes bound with M = 1, in the spirit of Rambachan and Roth 2023), "
          f"the 0..+1 sum could be biased by up to {200*maxpre:.1f}.", ""]

    # ---------------------------------------------------------------- 4. permutation intervals for post-hoc rows
    L += ["## 4. Post-hoc rows with inverted permutation intervals", "", "| Row | Effect | p | 95% CI |", "|---|---|---|---|"]
    TP = []

    def row(key, lab, model, s_, pick):
        rr = run(model, s_, {"s": pick}, nxt())["s"]
        put("P" + key, rr)
        L.append(f"| {lab} | {f1(rr['e'])} | {rr['p']:.3f} | {fci(rr['ci'])} |")
        TP.append((lab, key))
        return rr
    row("Cap", "Pushes capped at 10 per developer-hour", XModel(w, "cap_gap", (0, 1)), sub, (0, 1))
    row("Act", "Share of heavy users who push at all", XModel(w, "act_gap", (0, 1)), sub, (0, 1))
    row("WideOn", "Hours -24..+24, one marker per incident: 0..+1", XModel(w, "gap", KS, onset=True), sub, (0, 1))
    row("Jun", "Window ends 30 June 2026", XModel(w[w.ts < "2026-07-01"], "gap", (0, 1)),
        sub[sub.end < pd.Timestamp("2026-07-01", tz="UTC")], (0, 1))
    w3 = w[w.ts >= "2026-06-01"]
    row("PerC", "June to August 2026 only", XModel(w3, "gap", (0, 1)), sub[sub.start >= pd.Timestamp("2026-06-01", tz="UTC")], (0, 1))
    row("Long", "Hours +2..+24 (exposure model, hours -3..+24)", XModel(w, "gap", tuple(range(-3, 25))), sub, tuple(range(2, 25)))
    # 2025 heavy users' tagged and untagged commits (same construction as audit_round3.py section 4)
    os.environ["AO_START"], os.environ["AO_END"] = "2025-06-01", "2025-10-01"
    importlib.reload(F); importlib.reload(P)
    g = F.in_window(pd.read_csv(ROOT / "data/derived/group_hour_panel.csv", parse_dates=["ts"]))
    Hh, C = "claude_heavy", "control"
    W = {v: g.pivot(index="ts", columns="group", values=v) for v in ["pushes", "commits", "claude_commits", "members"]}
    s = pd.DataFrame({"ts": W["pushes"].index})
    pm = lambda v, grp: (W[v][grp] / W["members"][grp]).values
    with np.errstate(divide="ignore", invalid="ignore"):
        s["tag"] = np.log(pm("claude_commits", Hh) + 1 / W["members"][Hh].values) - np.log(pm("commits", C))
        s["untag"] = np.log((W["commits"][Hh] - W["claude_commits"][Hh]).values / W["members"][Hh].values) - np.log(pm("commits", C))
    _, bad = F.drop_bad_hours(F.hourly_series(keep_bad=True))
    s = s[~s.ts.isin(bad)]
    s = s[np.isfinite(s[["tag", "untag"]]).all(axis=1)].reset_index(drop=True)
    s["date"] = s.ts.dt.strftime("%Y-%m-%d"); s["how"] = s.ts.dt.day_of_week * 24 + s.ts.dt.hour
    sub25 = P.treated(F.incidents())
    row("Untag", "2025: heavy users' untagged commits, 0..+1", XModel(s, "untag", (0, 1)), sub25, (0, 1))
    row("Tag", "2025: heavy users' tagged commits, 0..+1", XModel(s, "tag", (0, 1)), sub25, (0, 1))
    os.environ["AO_START"], os.environ["AO_END"] = "2025-10-15", "2026-08-16"
    importlib.reload(F); importlib.reload(P)
    L.append("")

    # ---------------------------------------------------------------- 5. who drops
    cl, pu = actor_data()
    hv = cl[cl.group == "claude_heavy"].set_index("actor")
    lt = cl[cl.group == "claude_light"].set_index("actor")
    chk = pu[pu.actor.isin(hv.index)].groupby("ts").pushes.sum().reindex(w.ts).fillna(0).values / len(hv)
    M["rvActorCheck"] = f"{np.max(np.abs(chk - w.ppm_heavy.values)):.2e}"
    q1, q2 = np.percentile(hv.tagged, [100 / 3, 200 / 3])
    tiers = {"TierA": hv.tagged <= q1, "TierB": (hv.tagged > q1) & (hv.tagged <= q2), "TierC": hv.tagged > q2}
    HOD = hv[[f"h{i:02d}" for i in range(24)]].values
    tot = HOD.sum(1)
    quiet6 = np.array([min(np.r_[x, x][j:j + 6].sum() for j in range(24)) for x in HOD]) / np.maximum(tot, 1)
    auto = pd.Series((hv.active_hours.values / 672 >= 0.30) | (quiet6 >= 0.10) | (hv.max_pushes_hour.values >= 50),
                     index=hv.index)
    M.update(rvTierCutA=f"{q1:.0f}", rvTierCutB=f"{q2:.0f}", rvAutoN=str(int(auto.sum())),
             rvAutoPct=f"{100*auto.mean():.1f}", rvHeavyN=str(len(hv)))
    info = {}
    for nm, mem in list(tiers.items()) + [("NoAuto", ~auto), ("Auto", auto)]:
        info[nm] = subgroup_gap(w, pu, pd.Series(mem.values, index=hv.index), f"gap_{nm}")
    w["tier_diff"] = w.gap_TierC - w.gap_TierA
    # own working hours: hours of day (UTC) holding at least 1/24 of the account's classification-window pushes
    own = HOD / np.maximum(tot, 1)[:, None] >= 1 / 24
    own_df = pd.DataFrame(own, index=hv.index)
    pu_h = pu[pu.actor.isin(hv.index)].copy()
    pu_h["hod"] = pu_h.ts.dt.hour
    flag = own_df.values[hv.index.get_indexer(pu_h.actor), pu_h.hod.values]
    n_own = own.sum(0)                         # accounts for which each hour of day is an own hour
    for nm, msk, den in [("OwnIn", flag, n_own), ("OwnOut", ~flag, len(hv) - n_own)]:
        sm_ = pu_h[msk].groupby("ts").pushes.sum().reindex(w.ts).fillna(0).values
        ppm = sm_ / den[w.ts.dt.hour.values]
        w[f"gap_{nm}"] = np.log(np.where(ppm > 0, ppm, np.nan)) - np.log(w.ppm_control.values)
    w["own_diff"] = w.gap_OwnIn - w.gap_OwnOut
    M.update(rvOwnHours=f"{own.sum(1).mean():.1f}", rvOwnShare=f"{100*pu_h[flag].pushes.sum()/pu_h.pushes.sum():.0f}")
    L += ["## 5. Who drops (registered specification, hours 0..+1; accounts from data/derived/actor_*.csv)", "",
          f"Account-level panel reproduces the heavy cohort's pushes per member (max abs. difference {M['rvActorCheck']}).",
          f"Intensity tiers of heavy users by tagged commits in the classification window: <= {q1:.0f}, {q1+1:.0f}-{q2:.0f}, > {q2:.0f}.",
          f"Flagged as possibly automated ({int(auto.sum())} of {len(hv)}): pushed in >= 30% of the 672 classification hours, "
          f"or >= 10% of pushes in the account's quietest six consecutive UTC hours, or >= 50 pushes in one hour.",
          f"Own working hours: UTC hours of day holding >= 1/24 of the account's classification pushes (mean "
          f"{own.sum(1).mean():.1f} hours a day; {M['rvOwnShare']}% of outcome-window pushes fall in them).", "",
          "| Outcome | Accounts | Hours dropped (no pushes) | Effect | p | 95% CI |", "|---|---|---|---|---|---|"]
    TH = []
    for key, col, lab, n in [("HL", "heavy_light", "Heavy minus light users (direct test)", ""),
                             ("Light", "gap_claude_light", "Light users (1-39 tagged commits)", "33,173"),
                             ("TierA", "gap_TierA", f"Heavy, lowest third ({40}-{q1:.0f} tagged)", info["TierA"][0]),
                             ("TierB", "gap_TierB", f"Heavy, middle third ({q1+1:.0f}-{q2:.0f} tagged)", info["TierB"][0]),
                             ("TierC", "gap_TierC", f"Heavy, top third (> {q2:.0f} tagged)", info["TierC"][0]),
                             ("TierDiff", "tier_diff", "Top third minus lowest third", ""),
                             ("OwnIn", "gap_OwnIn", "Heavy, pushes in own working hours", len(hv)),
                             ("OwnOut", "gap_OwnOut", "Heavy, pushes outside own working hours", len(hv)),
                             ("OwnDiff", "own_diff", "Own hours minus other hours", ""),
                             ("NoAuto", "gap_NoAuto", "Heavy, without flagged accounts", info["NoAuto"][0]),
                             ("Auto", "gap_Auto", "Flagged accounts only", info["Auto"][0])]:
        d_ = w[np.isfinite(w[col])].reset_index(drop=True)
        rr = run(XModel(d_, col, (0, 1)), sub, std, nxt())["s"]
        put("H" + key, rr)
        L.append(f"| {lab} | {n} | {len(w) - len(d_)} | {f1(rr['e'])} | {rr['p']:.3f} | {fci(rr['ci'])} |")
        TH.append((lab, key))
    # cohort drift: share of each cohort that pushes at least once in each month
    pu["month"] = pu.ts.dt.strftime("%Y-%m")
    act = pd.DataFrame({
        "heavy": pu[pu.actor.isin(hv.index)].groupby("month").actor.nunique() / len(hv),
        "light": pu[pu.actor.isin(lt.index)].groupby("month").actor.nunique() / len(lt)})
    L += ["", "Cohort drift: share of each cohort with at least one push in the month", "",
          act.map(lambda x: f"{100*x:.0f}%").to_string(), ""]
    M.update(rvDriftHeavyFirst=f"{100*act.heavy.iloc[0]:.0f}", rvDriftHeavyJun=f"{100*act.heavy.loc['2026-06']:.0f}",
             rvDriftLightFirst=f"{100*act.light.iloc[0]:.0f}", rvDriftLightJun=f"{100*act.light.loc['2026-06']:.0f}")

    # ---------------------------------------------------------------- 6. bookkeeping
    m01 = XModel(w, "gap", (0, 1))
    b = m01.coefs(sub, m01.y[:, None])[:, 0]
    a = float(b.sum())
    M.update(rvBZero=f"{100*b[0]:.1f}", rvBOne=f"{100*b[1]:.1f}", rvSumPct=f"{100*(np.exp(a)-1):.1f}",
             rvPerHourPct=f"{100*(np.exp(a/2)-1):.1f}", rvPerHourPctAbs=f"{abs(100*(np.exp(a/2)-1)):.1f}",
             rvZeroPctAbs=f"{abs(100*(np.exp(b[0])-1)):.1f}")
    oth, ap = reg["Other"][1]["e"], reg["App"][1]["e"]
    M.update(rvOtherThree=f"{100*oth:.3f}", rvAppThree=f"{100*ap:.3f}")
    L += ["## 6. Bookkeeping", "",
          f"Registered model: hour 0 {100*b[0]:+.2f}, hour +1 {100*b[1]:+.2f}, sum {100*a:+.2f} log points. "
          f"exp(sum)-1 = {100*(np.exp(a)-1):+.1f}% (one hour's pushes lost in total); spread evenly over two hours "
          f"exp(sum/2)-1 = {100*(np.exp(a/2)-1):+.1f}% per hour; hour 0 alone {100*(np.exp(b[0])-1):+.1f}%.",
          f"The two +3.1 estimates are different numbers: other-AI users {100*oth:+.3f}, claude.ai-only incidents "
          f"{100*ap:+.3f}; their placebo ranges and p-values also differ (results_confirmation.md).",
          "The 330 hour shifts in audit_round3.py are every shift k with 4 <= |k| <= 168 hours: 165 earlier + 165 later.", ""]

    # ---------------------------------------------------------------- 7. intervals for the rest of Table audit
    # (added after the claims check; own seed block so the draws of sections 1-6 are unchanged)
    k7 = iter(range(500, 1000))
    nx7 = lambda: SEED + next(k7)
    L += ["## 7. Inverted permutation intervals for the remaining rows of the paper's Table audit", "",
          "| Row | Effect | p | 95% CI |", "|---|---|---|---|"]

    def row7(key, lab, model, s_, picks):
        rr = run(model, s_, picks, nx7())
        for pk_lab, r_ in rr.items():
            put("X" + key + pk_lab, r_)
            L.append(f"| {lab}: {pk_lab} | {f1(r_['e'])} | {r_['p']:.3f} | {fci(r_['ci'])} |")
    cap1 = sub.copy(); cap1["end"] = np.minimum(cap1.end, cap1.start + H1)
    row7("CapOne", "Exposure -3..+4, incidents capped at 1 h", XModel(w, "gap", EV), cap1, {"Pre": (-3, -2, -1), "Main": (0, 1)})
    row7("On", "One marker per incident, hours -6..+24", XModel(w, "gap", tuple(range(-6, 25)), onset=True), sub,
         {"Pre": (-3, -2, -1), "Main": (0, 1), "Post": tuple(range(2, 25))})
    row7("Long", "Exposure, hours -3..+24", XModel(w, "gap", tuple(range(-3, 25))), sub, {"Main": (0, 1), "Post": tuple(range(2, 25))})
    jul = pd.Timestamp("2026-08-01", tz="UTC")
    row7("Jul", "Window ends 31 July 2026", XModel(w[w.ts < jul], "gap", (0, 1)), sub[sub.end < jul], {"S": (0, 1)})
    row7("Short", "Drop incidents longer than 6 h", XModel(w, "gap", (0, 1)), sub[sub.hours <= 6], {"S": (0, 1)})
    cap3 = sub.copy(); cap3["end"] = np.minimum(cap3.end, cap3.start + 3 * H1)
    row7("CapThree", "Incidents capped at 3 h", XModel(w, "gap", (0, 1)), cap3, {"S": (0, 1)})
    wm = w.copy(); wm["howm"] = wm.how.astype(str) + "_" + wm.ts.dt.strftime("%Y-%m")
    row7("HowMonth", "Hour-of-week x month fixed effects", XModel(wm, "gap", (0, 1), fe=("date", "howm")), sub, {"S": (0, 1)})
    for key, lab, a_, b_ in [("PerA", "Oct 2025 - Feb 2026", "2025-10-01", "2026-03-01"), ("PerB", "Mar - May 2026", "2026-03-01", "2026-06-01")]:
        lo_, hi_ = pd.Timestamp(a_, tz="UTC"), pd.Timestamp(b_, tz="UTC")
        ww = w[(w.ts >= lo_) & (w.ts < hi_)]
        row7(key, lab, XModel(ww, "gap", (0, 1)), sub[(sub.start >= lo_) & (sub.end < hi_)], {"S": (0, 1)})
    # time of day of incidents: share starting in each 6-hour UTC block, treated vs placebo incidents
    blk = lambda d: (d.start.dt.hour // 6).value_counts(normalize=True).reindex(range(4)).fillna(0)
    tod = pd.DataFrame({"treated": blk(sub), "claude.ai-only": blk(app), "Copilot": blk(cop)})
    tod.index = ["00-05 UTC", "06-11 UTC", "12-17 UTC", "18-23 UTC"]
    L += ["", "Start times of incidents by 6-hour UTC block (share of incidents)", "", tod.map(lambda x: f"{100*x:.0f}%").to_string(), ""]
    M.update({f"rvTod{n}{c}": f"{100*tod.iloc[i][col]:.0f}" for i, n in enumerate(["A", "B", "C", "D"])
              for c, col in [("Tr", "treated"), ("App", "claude.ai-only"), ("Cop", "Copilot")]})

    # ---------------------------------------------------------------- 8. checks asked for by the round-5 skeptic
    k8 = iter(range(1000, 1500))
    nx8 = lambda: SEED + next(k8)
    L += ["## 8. Further checks (round 5)", ""]
    # 8a. Random re-timing benchmark: move as many randomly chosen treated incidents earlier by the same amounts
    moves = ((sub.start - rt1.start) / H1)[rt1.start < sub.start].values
    mev, m01 = XModel(w, "gap", EV), XModel(w, "gap", (0, 1))
    ix_pre = [EV.index(x) for x in (-3, -2, -1)]
    def pt(model, s_, ix):
        return float(model.coefs(s_, model.y[:, None])[ix, 0].sum())
    rule_pre, rule_reg = pt(mev, rt1, ix_pre), pt(m01, rt1, [0, 1])
    rng8 = np.random.default_rng(SEED + 999)
    bp, br = [], []
    for _ in range(200):
        s_ = sub.copy()
        idx = rng8.choice(len(s_), len(moves), replace=False)
        shift = np.zeros(len(s_))
        shift[idx] = rng8.permutation(moves)
        s_["start"] = s_.start - pd.to_timedelta(np.round(shift * 3600e6).astype(np.int64), unit="us")
        bp.append(pt(mev, s_, ix_pre)); br.append(pt(m01, s_, [0, 1]))
    bp, br = np.array(bp), np.array(br)
    share = float(np.mean(np.abs(bp) < abs(rule_pre)))
    M.update(rvRandPreMean=f"{100*bp.mean():.1f}", rvRandPreSD=f"{100*bp.std():.1f}", rvRandRegMean=f"{100*br.mean():.1f}",
             rvRandRegSD=f"{100*br.std():.1f}", rvRandShare=f"{100*share:.0f}")
    L += [f"Random re-timing benchmark (200 draws): {len(moves)} randomly chosen treated incidents moved earlier by the same "
          f"amounts. Hours -3..-1: rule {f1(rule_pre)}, random mean {f1(bp.mean())} (sd {100*bp.std():.1f}); "
          f"registered statistic: rule {f1(rule_reg)}, random mean {f1(br.mean())} (sd {100*br.std():.1f}). "
          f"{100*share:.0f}% of random re-timings shrink the dip more than the rule.", ""]
    # 8b. Heavy users by tagged share; light users by tagged commits; automated-account criteria one at a time
    tshare = hv.tagged / hv.commits.clip(lower=1)
    s1, s2 = np.percentile(tshare, [100 / 3, 200 / 3])
    groups8 = {"ShareA": tshare <= s1, "ShareC": tshare > s2,
               "LightA": pd.Series(lt.tagged.values <= 9, index=lt.index), "LightB": pd.Series(lt.tagged.values >= 10, index=lt.index),
               "AutoActive": ~pd.Series(hv.active_hours.values / 672 >= 0.30, index=hv.index),
               "AutoQuiet": ~pd.Series(quiet6 >= 0.10, index=hv.index),
               "AutoBurst": ~pd.Series(hv.max_pushes_hour.values >= 50, index=hv.index),
               "AutoLoose": ~pd.Series((hv.active_hours.values / 672 >= 0.20) | (quiet6 >= 0.05) | (hv.max_pushes_hour.values >= 30), index=hv.index)}
    n8 = {}
    for nm, mem in groups8.items():
        n8[nm] = subgroup_gap(w, pu, mem, f"gap_{nm}")[0]
    w["share_diff"] = w.gap_ShareC - w.gap_ShareA
    auto_share = pu_h[pu_h.actor.isin(auto[auto].index)].pushes.sum() / pu_h.pushes.sum()
    M.update(rvShareCutA=f"{s1:.2f}", rvShareCutB=f"{s2:.2f}", rvAutoPushShare=f"{100*auto_share:.0f}",
             rvLooseN=str(int((~groups8["AutoLoose"]).sum())))
    L += [f"Tagged-share thirds of heavy users: <= {s1:.2f}, > {s2:.2f}. Flagged accounts make {100*auto_share:.0f}% of heavy "
          f"users' outcome-window pushes. Looser flag (>= 20% of hours, >= 5% in quietest six hours, or >= 30 pushes in an hour): "
          f"{int((~groups8['AutoLoose']).sum())} accounts.", "", "| Outcome | Accounts | Effect | p | 95% CI |", "|---|---|---|---|---|"]
    for key, col, lab in [("ShareA", "gap_ShareA", "Heavy, lowest third by tagged share"), ("ShareC", "gap_ShareC", "Heavy, top third by tagged share"),
                          ("ShareDiff", "share_diff", "Top minus lowest third by tagged share"),
                          ("LightA", "gap_LightA", "Light, 1-9 tagged"), ("LightB", "gap_LightB", "Light, 10-39 tagged"),
                          ("AutoActive", "gap_AutoActive", "Heavy without accounts active in >= 30% of hours"),
                          ("AutoQuiet", "gap_AutoQuiet", "Heavy without accounts with >= 10% of pushes in quietest six hours"),
                          ("AutoBurst", "gap_AutoBurst", "Heavy without accounts with >= 50 pushes in an hour"),
                          ("AutoLoose", "gap_AutoLoose", "Heavy without accounts flagged by the looser rule")]:
        d_ = w[np.isfinite(w[col])].reset_index(drop=True)
        rr = run(XModel(d_, col, (0, 1)), sub, std, nx8())["s"]
        put("H" + key, rr)
        L.append(f"| {lab} | {n8.get(key, '')} | {f1(rr['e'])} | {rr['p']:.3f} | {fci(rr['ci'])} |")
    L.append("")

    # ---------------------------------------------------------------- tables for the paper
    T = [r"\begin{table}[t]\centering\small", r"\caption{Every test in the registered plan, October 2025 to August 2026}\label{tab:registered}",
         r"\begin{tabular}{lrrrrc}\toprule", r" & Incidents & Effect & Perm.\ $p$ & Holm $p$ & 95\% interval\\\midrule"]
    for i, (lab, n, e, rp, hol, lo, hi) in enumerate(TR):
        if i == 0:
            T.append(r"\multicolumn{6}{l}{\emph{Primary test (heavy users)}}\\")
        if i == 1:
            T.append(r"\multicolumn{6}{l}{\emph{Other groups, Holm-adjusted across these three}}\\")
        if i == 4:
            T.append(r"\multicolumn{6}{l}{\emph{Heavy users, registered without adjustment}}\\")
        lab_t = {"Primary: heavy Claude users": r"\textbf{Heavy Claude users}", "All Claude users (Holm family)": "All Claude users",
                 "Light Claude users (Holm family)": "Light Claude users",
                 "Other-AI users, placebo group (Holm family)": "Other-AI users (placebo group)",
                 "Catch-up: hours 0..+3 summed": "Catch-up: incident hour and next three",
                 "Critical incidents only": "Critical incidents only", "Major incidents only": "Major incidents only",
                 "Placebo treatment: claude.ai-only incidents": "claude.ai-only incidents (placebo)",
                 "Cross-placebo: GitHub Copilot incidents": "GitHub Copilot incidents (placebo)"}[lab]
        T.append(f"{lab_t} & {n} & ${e}$ & {rp} & {hol} & $[{lo}, {hi}]$ \\\\")
    T += [r"\bottomrule\end{tabular}", r"\begin{minipage}{.95\linewidth}\footnotesize\vspace{3pt}",
          r"Notes: Outcome: log pushes per member of the group minus the same for developers with no AI marker in their commits, hourly. "
          r"Effect: sum of the incident-hour and next-hour coefficients (hours 0 to 3 for catch-up), log points $\times100$, with date and hour-of-week fixed effects. "
          r"$p$-values are the registered ones (1{,}000 re-datings, \path{code/confirm.py}). The interval inverts a separate set of 1{,}000 re-datings: it is the set of constant total effects, spread evenly over the summed hours, that the permutation test does not reject at 5\% (\path{code/audit_review.py}). "
          r"The plan also listed weighting by group size and said it was unnecessary because group sizes are fixed; it was not run.",
          r"\end{minipage}\end{table}"]
    (OUT / "tex/tab_registered.tex").write_text("\n".join(T) + "\n")
    print("\n".join(L))
    (OUT / "results_review.md").write_text("\n".join(L) + "\n")
    (OUT / "tex/numbers_review.tex").write_text(
        "% Auto-generated by code/audit_review.py (outside-review checks, 2026-12-07). Do not edit by hand.\n" +
        "".join(f"\\newcommand{{\\{k_}}}{{{v}}}\n" for k_, v in M.items() if re.fullmatch(r"[A-Za-z]+", k_)))
    bad_keys = [k_ for k_ in M if not re.fullmatch(r"[A-Za-z]+", k_)]
    if bad_keys:
        print("macro names skipped (non-letters):", bad_keys)


if __name__ == "__main__":
    main()
