"""Pre-specified pooled test + permutation inference for rare incident hours.

Treatment: D_h = max(critical_code, major_code) exposure (Claude incidents touching the API or Claude Code,
severity major or critical). Effect = sum of coefficients on D at lags 0 and 1 (pushes trail commit creation).
Outcomes:
  (a) aggregate: log(1+Claude-trailer commits) with log listed commits, date FE, hour-of-week FE
  (b) group gap: log ppm(Claude users) - log ppm(controls), date FE, hour-of-week FE  [if panel exists]
Permutation: move every incident to the same weekday/hour in a randomly drawn other week of the sample
(preserves duration, time-of-day and day-of-week), re-estimate, 1000 draws. p = share of |placebo| >= |actual|.
FE are partialled out once (Frisch-Waugh) so each draw is a cheap regression.
"""
import pathlib
import numpy as np
import pandas as pd
import analyze_full as F

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
rng = np.random.default_rng(20261202)
NPERM = 1000


def residualize(df, cols, fe=("date", "how"), w=None):
    """Two-way FE demeaning by alternating projections (weighted group means if w is given)."""
    X = df[list(cols)].astype(float).copy()
    for _ in range(100):
        prev = X.copy()
        for f in fe:
            if w is None:
                X = X - X.groupby(df[f]).transform("mean")
            else:
                num = X.mul(w, axis=0).groupby(df[f]).transform("sum")
                den = pd.Series(w, index=X.index).groupby(df[f]).transform("sum")
                X = X - num.div(den, axis=0)
        if np.max(np.abs((X - prev).values)) < 1e-10:
            break
    return X


def treated(inc, scope="code", sev=("critical", "major")):
    sc = inc.code_scope if scope == "code" else ~inc.code_scope
    return inc[sc & inc.impact.isin(sev)]


def lag_matrix(ts, sub, lags):
    """Pooled exposure D_h = max over the incidents in `sub` (any severity/scope), then lags/leads of it."""
    X = F.exposure(ts, sub)
    d = pd.DataFrame({"ts": ts, "d": X.max(axis=1).values if len(sub) else np.zeros(len(ts))})
    return np.column_stack([F.tshift(d, "d", k) for k in lags])


def run(df, ycol, ctrl, inc, label, lags=(0, 1), keep=None, sub=None, stat="sum", n=NPERM, raw=False, pick=None,
        weight=None, save=None, valid_weeks=False):
    """Permutation test. keep: boolean mask of hours to estimate on (lags are built on the full series first).
    stat='sum': sum of coefficients on `pick` (default: all `lags`); stat='joint': sum of their squares (joint test).
    All `lags` enter the regression; `pick` selects which coefficients form the statistic.
    save: path to write the actual estimate and the placebo draws (x100) as CSV.
    valid_weeks: draw each incident's shift only among the weeks that keep it inside the sample (default: draw from
    all weeks and drop incidents that land outside, as in the main results)."""
    pick = list(lags) if pick is None else list(pick)
    idx = [list(lags).index(k) for k in pick]
    df = df.reset_index(drop=True)
    ts = df.ts
    keep = np.ones(len(df), bool) if keep is None else np.asarray(keep).copy()
    keep &= np.isfinite(df[ycol].values) & (np.isfinite(df[ctrl].values) if ctrl else True)
    wt = None
    if weight is not None:   # precision weights: WLS via weighted demeaning + sqrt-weighted least squares
        wt = df.loc[keep, weight].reset_index(drop=True).values.astype(float)
        keep_w = np.isfinite(wt) & (wt > 0)
        assert keep_w.all(), "weights must be positive"
    sub = treated(inc) if sub is None else sub
    fe_df = df.loc[keep, ["date", "how"]].reset_index(drop=True)
    cols = [ycol] + ([ctrl] if ctrl else [])
    R = residualize(pd.concat([df.loc[keep, cols].reset_index(drop=True), fe_df], axis=1), cols, w=wt)
    sw = np.sqrt(wt) if wt is not None else 1.0
    y_r = R[ycol].values * sw; c_r = R[ctrl].values * sw if ctrl else None

    def est(s_):
        L = lag_matrix(ts, s_, lags)[keep]
        Ld = pd.DataFrame(L, columns=[f"l{i}" for i in range(L.shape[1])])
        Lr = residualize(pd.concat([Ld, fe_df], axis=1), list(Ld.columns), w=wt).values
        Lr = Lr * (sw[:, None] if wt is not None else 1.0)
        Z = np.column_stack([Lr] + ([c_r] if c_r is not None else []))
        bb = np.linalg.lstsq(Z, y_r, rcond=None)[0][idx]
        return bb.sum() if stat == "sum" else float((bb ** 2).sum())

    actual = est(sub)
    nweeks = int((ts.max() - ts.min()).days // 7)
    weeks = np.array([w for w in range(-nweeks, nweeks + 1) if w != 0])
    lo, hi = ts.min(), ts.max()
    if valid_weeks:
        ok = [weeks[(sub.start.iloc[i] + pd.to_timedelta(weeks * 7, unit="D") >= lo) &
                    (sub.end.iloc[i] + pd.to_timedelta(weeks * 7, unit="D") <= hi)] for i in range(len(sub))]
    draws = []
    for _ in range(n):
        if valid_weeks:
            wk = np.array([rng.choice(o) for o in ok])
        else:
            wk = rng.choice(weeks, len(sub))
        shift = pd.to_timedelta(wk * 7, unit="D")
        p = sub.copy(); p["start"] = p.start + shift; p["end"] = p.end + shift
        p = p[(p.start >= lo) & (p.end <= hi)]
        draws.append(est(p))
    draws = np.array(draws)
    if save is not None:
        pd.DataFrame({"actual": 100 * actual, "draw": 100 * draws}).to_csv(save, index=False)
    pval = np.mean(np.abs(draws) >= abs(actual)) if stat == "sum" else np.mean(draws >= actual)
    if raw:
        return actual, draws, pval
    if stat == "joint":
        return f"| {label} | stat {actual*1e4:.1f} | 95th pct {np.percentile(draws, 95)*1e4:.1f} | {pval:.3f} |"
    return (f"| {label} | {100*actual:+.1f}% | [{100*np.percentile(draws, 2.5):+.1f}, {100*np.percentile(draws, 97.5):+.1f}] | "
            f"{pval:.3f} |")


def main():
    s = F.hourly_series()
    s["date"] = s.ts.dt.strftime("%Y-%m-%d"); s["how"] = s.ts.dt.day_of_week * 24 + s.ts.dt.hour
    s["y"] = np.log1p(s.claude); s["y_other"] = np.log1p(s.other); s["l_listed"] = np.log1p(s.listed)
    s["share"] = s.claude / s.listed.clip(lower=1)
    inc = F.incidents()
    n_h = (F.exposure(s.ts, inc[inc.code_scope & inc.impact.isin(["critical", "major"])])[["critical_code", "major_code"]]
           .max(axis=1) > 0).sum()
    lines = ["# Pooled test with permutation inference", "",
             f"Treatment: Claude incidents (major or critical) touching the API or Claude Code; {n_h} exposed hours. "
             "Effect = coefficients at lag 0 + lag 1 (≈ % change, summed over the incident hour and the next). "
             f"Permutation: incidents re-dated to the same weekday/hour in a random other week; {NPERM} draws.", "",
             "| Outcome | Effect | Placebo 95% range | Permutation p |", "|---|---|---|---|"]
    lines.append(run(s, "y", "l_listed", inc, "log Claude-trailer commits (aggregate)",
                     save=OUT / f"perm_draws_main{F.TAG}.csv"))
    lines.append(run(s, "share", None, inc, "Claude share of listed commits (pp ×100)"))
    lines.append(run(s, "y_other", "l_listed", inc, "log other-AI commits (placebo outcome)"))
    gp = ROOT / "data/derived/group_hour_panel.csv"
    w = None
    if gp.exists():
        from groups_io import load_wide
        w = load_wide(gp)
        ratios = []
        for grp, lab in [("claude_user", "Claude users"), ("claude_heavy", "Heavy Claude users"), ("claude_light", "Light Claude users")]:
            if f"gap_{grp}" not in w:
                continue
            fs = run(w, f"fs_{grp}", None, inc, f"{lab}: tagged commits per member (first stage, π)", raw=True)
            rf = run(w, f"gap_{grp}", None, inc, f"{lab}: pushes vs non-AI devs (reduced form, ρ)", raw=True,
                     save=OUT / f"perm_draws_heavy{F.TAG}.csv" if grp == "claude_heavy" else None)
            for (a, d, pv), lab2 in [(fs, f"{lab}: tagged commits per member (first stage, π)"),
                                     (rf, f"{lab}' pushes vs non-AI devs (within-hour gap, ρ)")]:
                lines.append(f"| {lab2} | {100*a:+.1f}% | [{100*np.percentile(d, 2.5):+.1f}, {100*np.percentile(d, 97.5):+.1f}] | {pv:.3f} |")
            tau = w[f"tau_{grp}"].mean()
            ratios.append(f"- {lab}: ρ = {100*rf[0]:+.1f}, π = {100*fs[0]:+.1f}, elasticity ρ/π = {rf[0]/fs[0]:.2f}; "
                          f"tagged share of their commits τ = {tau:.2f}; unreplaced share (ρ/π)/τ = {rf[0]/fs[0]/tau:.2f}")
        lines.append(run(w, "gap_other_ai", None, inc, "Other-AI users' pushes vs non-AI devs (placebo group)"))
    # Precision-weighted (WLS) versions: weight = predetermined expected count, so sparse early hours count less.
    # Aggregate: trailing 7-day mean of hourly Claude-tagged commits (lagged one hour). Groups: lagged group size.
    s["w_agg"] = s.claude.rolling(168, min_periods=1).mean().shift(1).bfill().clip(lower=0.5)
    lines.append(run(s, "y", "l_listed", inc, "WLS: log Claude-trailer commits (aggregate)", weight="w_agg"))
    if w is not None:
        for grp, lab in [("claude_user", "Claude users"), ("claude_heavy", "Heavy Claude users")]:
            if f"gap_{grp}" in w:
                w[f"w_{grp}"] = w[f"members_{grp}"].clip(lower=1)
                lines.append(run(w, f"fs_{grp}", None, inc, f"WLS: {lab}: tagged commits per member (π)", weight=f"w_{grp}"))
                lines.append(run(w, f"gap_{grp}", None, inc, f"WLS: {lab}' pushes vs non-AI devs (ρ)", weight=f"w_{grp}"))
    inc_all = F.incidents(drop_common=False)
    lines.append(run(s, "y", "l_listed", inc_all, "Robustness: log Claude-trailer commits, incl. 12 Jun 2025 GCP outage"))
    if w is not None:
        lines.append(run(w, "gap_claude_user", None, inc_all, "Robustness: Claude users' gap, incl. 12 Jun 2025 GCP outage"))
    if w is not None and ratios:
        lines += ["", "Elasticity of pushes to tagged commits (ρ/π). With no substitution it equals τ, the tagged share of the group's commits; (ρ/π)/τ is the share of lost AI-assisted work not replaced by other work in the same hours (point estimates):", ""] + ratios
    (OUT / f"results_permutation{F.TAG}.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
