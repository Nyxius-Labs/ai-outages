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


def residualize(df, cols, fe=("date", "how")):
    """Two-way FE demeaning by alternating projections."""
    X = df[list(cols)].astype(float).copy()
    for _ in range(50):
        prev = X.copy()
        for f in fe:
            X = X - X.groupby(df[f]).transform("mean")
        if np.max(np.abs((X - prev).values)) < 1e-10:
            break
    return X


def effect(y_r, D, ctrl_r):
    """OLS of residualized y on residualized [D_L0, D_L1, controls]; return b0+b1."""
    Z = np.column_stack([D[:, 0], D[:, 1]] + ([ctrl_r] if ctrl_r is not None else []))
    b = np.linalg.lstsq(Z, y_r, rcond=None)[0]
    return b[0] + b[1]


def build_D(ts, inc, fe_df):
    sub = inc[inc.code_scope & inc.impact.isin(["critical", "major"])]
    X = F.exposure(ts, sub)
    d = np.maximum(X["critical_code"].values, X["major_code"].values)
    D = pd.DataFrame({"L0": d, "L1": pd.Series(d).shift(1).fillna(0).values})
    return residualize(pd.concat([D, fe_df], axis=1), ["L0", "L1"]).values


def run(df, ycol, ctrl, inc, label):
    fe_df = df[["date", "how"]].reset_index(drop=True)
    cols = [ycol] + ([ctrl] if ctrl else [])
    R = residualize(pd.concat([df[cols].reset_index(drop=True), fe_df], axis=1), cols)
    y_r = R[ycol].values; c_r = R[ctrl].values if ctrl else None
    D = build_D(df.ts.reset_index(drop=True), inc, fe_df)
    actual = effect(y_r, D, c_r)
    weeks = np.arange(-17, 18)
    draws = []
    sub = inc[inc.code_scope & inc.impact.isin(["critical", "major"])]
    lo, hi = df.ts.min(), df.ts.max()
    for _ in range(NPERM):
        shift = pd.to_timedelta(rng.choice(weeks[weeks != 0], len(sub)) * 7, unit="D")
        p = sub.copy(); p["start"] = p.start + shift; p["end"] = p.end + shift
        p = p[(p.start >= lo) & (p.end <= hi)]
        draws.append(effect(y_r, build_D(df.ts.reset_index(drop=True), p, fe_df), c_r))
    draws = np.array(draws)
    pval = np.mean(np.abs(draws) >= abs(actual))
    return (f"| {label} | {100*actual:+.1f}% | [{100*np.percentile(draws,2.5):+.1f}, {100*np.percentile(draws,97.5):+.1f}] | "
            f"{pval:.3f} |")


def main():
    s = pd.read_csv(ROOT / "data/derived/hourly_series.csv", parse_dates=["ts"])
    s["ts"] = pd.to_datetime(s.ts, utc=True)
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
    lines.append(run(s, "y", "l_listed", inc, "log Claude-trailer commits (aggregate)"))
    lines.append(run(s, "share", None, inc, "Claude share of listed commits (pp ×100)"))
    lines.append(run(s, "y_other", "l_listed", inc, "log other-AI commits (placebo outcome)"))
    gp = ROOT / "data/derived/group_hour_panel.csv"
    if gp.exists() and sum(1 for _ in open(gp)) > 6000:
        g = pd.read_csv(gp, parse_dates=["ts"]); g["ts"] = pd.to_datetime(g.ts, utc=True)
        g["ppm"] = g.pushes / g.members
        w = g.pivot(index="ts", columns="group", values="ppm").reset_index()
        w["gap"] = np.log(w.claude_user) - np.log(w.control)
        w["gap_other"] = np.log(w.other_ai) - np.log(w.control)
        w["date"] = w.ts.dt.strftime("%Y-%m-%d"); w["how"] = w.ts.dt.day_of_week * 24 + w.ts.dt.hour
        lines.append(run(w, "gap", None, inc, "Claude users' pushes vs non-AI devs (within-hour gap)"))
        lines.append(run(w, "gap_other", None, inc, "Other-AI users' pushes vs non-AI devs (placebo group)"))
    inc_all = F.incidents(drop_common=False)
    lines.append(run(s, "y", "l_listed", inc_all, "Robustness: log Claude-trailer commits, incl. 12 Jun 2025 GCP outage"))
    if gp.exists():
        lines.append(run(w, "gap", None, inc_all, "Robustness: Claude users' gap, incl. 12 Jun 2025 GCP outage"))
    (OUT / "results_permutation.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
