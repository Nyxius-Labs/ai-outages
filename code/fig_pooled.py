"""Headline figure: pooled Claude incidents (major/critical, API or Claude Code) event study, permutation bands.

Outcome: log(1+Claude-trailer commits per hour) net of date FE, hour-of-week FE and log listed commits.
Regressors: pooled incident exposure at leads -3..-1 and lags 0..4.
Band: 2.5-97.5 percentiles of the same coefficients when incidents are re-dated to random other weeks.
Coefficients converted to % with exp(b)-1.
"""
import pathlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import analyze_full as F
from permutation import residualize

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT, FIG = ROOT / "output", ROOT / "figures"
KS = list(range(-3, 5))
rng = np.random.default_rng(7)
NPERM = 500


def design(ts, sub, fe_df):
    X = F.exposure(ts, sub)
    d = pd.Series(np.maximum(X["critical_code"].values, X["major_code"].values))
    D = pd.DataFrame({f"k{k}": d.shift(k).fillna(0).values for k in KS})
    return residualize(pd.concat([D, fe_df], axis=1), list(D.columns)).values


def main():
    s = pd.read_csv(ROOT / "data/derived/hourly_series.csv", parse_dates=["ts"])
    s["ts"] = pd.to_datetime(s.ts, utc=True)
    s["date"] = s.ts.dt.strftime("%Y-%m-%d"); s["how"] = s.ts.dt.day_of_week * 24 + s.ts.dt.hour
    s["y"] = np.log1p(s.claude); s["l_listed"] = np.log1p(s.listed)
    fe = s[["date", "how"]].reset_index(drop=True)
    R = residualize(pd.concat([s[["y", "l_listed"]].reset_index(drop=True), fe], axis=1), ["y", "l_listed"])
    inc = F.incidents()
    sub = inc[inc.code_scope & inc.impact.isin(["critical", "major"])]

    def fit(D):
        Z = np.column_stack([D, R.l_listed.values])
        return np.linalg.lstsq(Z, R.y.values, rcond=None)[0][:len(KS)]

    b = fit(design(s.ts.reset_index(drop=True), sub, fe))
    lo, hi = s.ts.min(), s.ts.max()
    weeks = np.array([w for w in range(-17, 18) if w != 0])
    draws = []
    for _ in range(NPERM):
        p = sub.copy(); sh = pd.to_timedelta(rng.choice(weeks, len(p)) * 7, unit="D")
        p["start"] += sh; p["end"] += sh; p = p[(p.start >= lo) & (p.end <= hi)]
        draws.append(fit(design(s.ts.reset_index(drop=True), p, fe)))
    draws = np.array(draws)
    pct = lambda v: 100 * (np.exp(v) - 1)
    band_lo, band_hi = np.percentile(draws, 2.5, axis=0), np.percentile(draws, 97.5, axis=0)
    pd.DataFrame({"rel_hour": KS, "effect_pct": pct(b), "placebo_lo_pct": pct(band_lo),
                  "placebo_hi_pct": pct(band_hi)}).to_csv(OUT / "pooled_event_study.csv", index=False)

    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=220)
    ax.fill_between(KS, pct(band_lo), pct(band_hi), color="grey", alpha=.25, lw=0,
                    label="95% range when outages are moved to random other weeks")
    ax.plot(KS, pct(b), "o-", color="#d95f02", lw=1.8, ms=5, label="Actual Claude outages (API / Claude Code)")
    ax.axhline(0, color="black", lw=.8)
    ax.axvspan(-.5, .5, color="#d95f02", alpha=.08)
    ax.set_xticks(KS); ax.set_xticklabels([f"{k:+d}" if k else "outage\nhour" for k in KS])
    ax.set_xlabel("Hours relative to outage"); ax.set_ylabel("Claude Code-tagged commits pushed\n(% vs. normal for that hour)")
    ax.set_title("When Claude goes down, Claude Code commits on GitHub drop, then return",
                 loc="left", fontsize=10.5)
    ax.legend(frameon=False, fontsize=7.5, loc="lower right"); ax.spines[["top", "right"]].set_visible(False)
    fig.text(.01, .005, f"{len(sub)} major/critical incidents, Jun–Sep 2025. Date + hour-of-week FE, controls for total commits. "
             "Data: GH Archive, status.claude.com. Nyx(ius) Labs.", fontsize=5.8, color="grey")
    fig.tight_layout(); fig.savefig(FIG / "fig_headline_pooled.png"); plt.close(fig)
    print(pd.read_csv(OUT / "pooled_event_study.csv").round(1).to_string(index=False))


if __name__ == "__main__":
    main()
