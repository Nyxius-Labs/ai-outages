"""Full design: all Anthropic status incidents, Jun-Sep 2025, against the hourly GitHub series.

Unit: UTC hour h (Jun 1 - Sep 30 2025, ~2,900 hours).
Outcome: log(1 + Claude-trailer commits pushed in h).
Controls: log(1 + all listed commits in h) and log(1 + other-AI commits) as a scale control.
Fixed effects: date FE (absorbs adoption growth and day-level shocks) + hour-of-week FE (diurnal/weekly cycle).
Treatment: share of hour h covered by an incident, split by
   severity (critical / major / minor) x scope (touches API or Claude Code vs. claude.ai/console only).
Leads/lags: exposure at h+1, h+2 (leads, pre-trend test) and h-1 .. h-3 (lags; pushes trail commit creation, catch-up).
SE: Newey-West HAC, 24 lags.
Placebo outcome: other-AI commits (Copilot/Codex/Cursor/Gemini/Aider) on the same regressors.
Run: PYTHONPATH=../.pylib python3 analyze_full.py
"""
import glob
import json
import pathlib
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIG, OUT = ROOT / "figures", ROOT / "output"
FIG.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
import os
# Sample window. Main spec: Jun-Sep 2025. AO_START=2025-02-24 gives the extended sample (Claude Code launch onward).
START = pd.Timestamp(os.environ.get("AO_START", "2025-06-01"), tz="UTC")
END = pd.Timestamp(os.environ.get("AO_END", "2025-10-01"), tz="UTC")
TAG = os.environ.get("AO_TAG", "")  # suffix for output files of non-default samples
CODE_COMPONENTS = ("Claude API", "Claude Code")
# Incidents caused by third-party infrastructure failures that hit many services at once (not Claude-specific).
# 2025-06-12: Google Cloud global outage (GH Archive itself lost hours 17-18 UTC that day).
COMMON_SHOCK_DATES = {"2025-06-12"}


def in_window(df):
    df = df.copy()
    df["ts"] = pd.to_datetime(df.ts, utc=True)
    return df[(df.ts >= START) & (df.ts < END)].reset_index(drop=True)


def tshift(df, col, k):
    """Value of `col` k hours earlier (k<0: later), matched on clock time, not row position, so gaps don't misalign."""
    v = pd.Series(df[col].values, index=df.ts)
    return v.reindex(df.ts - pd.Timedelta(hours=k)).fillna(0).values


def drop_bad_hours(s):
    """Drop hours GH Archive under-recorded: pushes < 50% of the centred one-week (168-hour) median
    (e.g. 8 Sep 2025 18-23 UTC, GitHub's Events API payload brownout, with ~1% of normal pushes)."""
    med = s.pushes.rolling(168, min_periods=24, center=True).median()
    bad = s.pushes < 0.5 * med
    return s[~bad].reset_index(drop=True), set(s.ts[bad])


def hourly_series(keep_bad=False):
    """Hourly aggregate series; cached in data/derived (set AO_REBUILD=1 to rebuild from data/hourly_full)."""
    cache = ROOT / "data/derived/hourly_series.csv"
    files = sorted(glob.glob(str(ROOT / "data/hourly_full/*.csv.gz")))
    if cache.exists():
        s = pd.read_csv(cache, parse_dates=["ts"])
        if not files or not os.environ.get("AO_REBUILD"):   # rigor audit: AO_REBUILD=1 now always rebuilds
            return in_window(s) if keep_bad else drop_bad_hours(in_window(s))[0]
    rows = []
    for f in files:
        d = pd.read_csv(f)
        d = d[d.is_bot == 0]
        h = pathlib.Path(f).name.replace(".csv.gz", "")
        day, hr = h.rsplit("-", 1)
        rows.append(dict(ts=pd.Timestamp(day, tz="UTC") + pd.Timedelta(hours=int(hr)),
                         actors=len(d), pushes=d.pushes.sum(), listed=d.commits_listed.sum(),
                         claude=d.claude_commits.sum(), other=d.other_ai_commits.sum(),
                         claude_devs=(d.claude_commits > 0).sum()))
    s = pd.DataFrame(rows).sort_values("ts")
    s.to_csv(cache, index=False)
    s = in_window(s)
    return s if keep_bad else drop_bad_hours(s)[0]


def incidents(sub="claude_incidents", drop_common=True):
    rows = []
    for f in glob.glob(str(ROOT / "data/status" / sub / "*.json")):
        try:
            i = json.load(open(f)).get("incident") or {}
        except json.JSONDecodeError:
            continue
        if not i or not i.get("resolved_at"):
            continue
        st = pd.Timestamp(i.get("started_at") or i["created_at"])
        en = pd.Timestamp(i["resolved_at"])
        comps = [c["name"] for c in i.get("components", [])]
        rows.append(dict(code=i["id"], name=i["name"], impact=i["impact"], start=st, end=en,
                         hours=(en - st) / pd.Timedelta(hours=1),
                         code_scope=any(any(k in c for k in CODE_COMPONENTS) for c in comps),
                         components="; ".join(comps)))
    inc = pd.DataFrame(rows)
    inc = inc[(inc.end > START) & (inc.start < END) & (inc.hours > 0) & (inc.hours <= 48)]
    if drop_common:
        inc = inc[~inc.start.dt.strftime("%Y-%m-%d").isin(COMMON_SHOCK_DATES)]
    return inc.sort_values("start")


def exposure(ts, inc):
    """Share of each hour covered by incidents, by severity x scope (max over overlapping incidents)."""
    cols = {}
    h0 = ts.values.astype("datetime64[ns]")
    h1 = h0 + np.timedelta64(1, "h")
    for sev in ["critical", "major", "minor"]:
        for scope, lab in [(True, "code"), (False, "app")]:
            sub = inc[(inc.impact == sev) & (inc.code_scope == scope)]
            x = np.zeros(len(ts))
            for _, r in sub.iterrows():
                s = np.datetime64(r.start.tz_convert(None)); e = np.datetime64(r.end.tz_convert(None))
                ov = (np.minimum(h1, e) - np.maximum(h0, s)) / np.timedelta64(1, "h")
                x = np.maximum(x, np.clip(ov, 0, 1))
            cols[f"{sev}_{lab}"] = x
    return pd.DataFrame(cols, index=ts.index)


def main():
    s = hourly_series()
    s["ts"] = pd.to_datetime(s.ts, utc=True)
    inc = incidents()
    inc.to_csv(OUT / "incidents_used.csv", index=False)
    X = exposure(s.ts, inc)
    cop = incidents("copilot_incidents")
    cop.to_csv(OUT / "copilot_incidents_used.csv", index=False)
    X["copilot"] = exposure(s.ts, cop.assign(impact="major", code_scope=True))["major_code"]
    s = pd.concat([s, X], axis=1)
    s["y"] = np.log1p(s.claude); s["y_other"] = np.log1p(s.other)
    s["l_listed"] = np.log1p(s.listed)
    s["date"] = s.ts.dt.strftime("%Y-%m-%d")
    s["how"] = s.ts.dt.day_of_week * 24 + s.ts.dt.hour
    treat = ["critical_code", "major_code", "minor_code", "critical_app", "major_app", "minor_app", "copilot"]
    # leads and lags of the main treatments
    terms = []
    for t in treat:
        for k in [-2, -1, 0, 1, 2, 3]:
            name = f"{t}_L{k}".replace("-", "m")
            s[name] = tshift(s, t, k)
            terms.append(name)
    s = s.dropna(subset=["y"])
    treat = [t for t in treat if (s[t] > 0).sum() >= 3]
    terms = [n for n in terms if any(n.startswith(t + "_") for t in treat)]
    lines = ["# Full-panel outage design: results", "",
             f"Hours: {len(s)} ({s.ts.min():%Y-%m-%d} to {s.ts.max():%Y-%m-%d}). Incidents used: {len(inc)} "
             f"({inc.impact.value_counts().to_dict()}; touching API/Claude Code: {int(inc.code_scope.sum())}).",
             "Outcome: log(1 + Claude-trailer commits pushed per hour). Date FE + hour-of-week FE + log listed commits. "
             "Coefficient × 100 ≈ % change for an hour fully covered by an incident. Newey-West SE (24 lags).",
             "L0 = same hour; L1..L3 = 1-3 hours after; Lm1, Lm2 = 1-2 hours before (leads; should be ~0).", ""]
    res = {}
    for yv, lab in [("y", "Claude-trailer commits"), ("y_other", "Other-AI commits (placebo outcome)")]:
        # Frisch-Waugh: partial out date and hour-of-week FE first, then OLS with Newey-West SEs on the
        # residualized regressors (HAC with ~320 FE dummies in the model is numerically degenerate).
        from permutation import residualize
        cols = [yv, "l_listed"] + terms
        R = residualize(s[cols + ["date", "how"]].reset_index(drop=True), cols)
        f = f"{yv} ~ 0 + " + " + ".join(terms) + " + l_listed"
        m = smf.ols(f, data=R).fit(cov_type="HAC", cov_kwds={"maxlags": 24})
        res[yv] = m
        lines += [f"## {lab}", "", "| Treatment | " + " | ".join(["Lead 2", "Lead 1", "Same hour", "Lag 1", "Lag 2", "Lag 3"]) + " |",
                  "|---|" + "---|" * 6]
        for t in treat:
            cells = []
            for k in [-2, -1, 0, 1, 2, 3]:
                n = f"{t}_L{k}".replace("-", "m")
                b, se = m.params[n], m.bse[n]
                star = "**" if abs(b / se) > 1.96 else ""
                cells.append(f"{star}{100*b:+.1f} ({100*se:.1f}){star}")
            hrs = (s[t] > 0).sum()
            lines.append(f"| {t} ({hrs} h exposed) | " + " | ".join(cells) + " |")
        lines.append("")
    (OUT / "results_full.md").write_text("\n".join(lines))
    print("\n".join(lines))

    # Figure: event-time coefficients for critical/major code-scope incidents
    m = res["y"]
    fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
    ks = [-2, -1, 0, 1, 2, 3]
    for t, c in [("critical_code", "#d95f02"), ("major_code", "#1b6ca8"), ("major_app", "grey")]:
        if f"{t}_L0" not in m.params:
            continue
        b = [100 * m.params[f"{t}_L{k}".replace("-", "m")] for k in ks]
        e = [196 * m.bse[f"{t}_L{k}".replace("-", "m")] for k in ks]
        off = {"critical_code": -.1, "major_code": 0, "major_app": .1}[t]
        ax.errorbar(np.array(ks) + off, b, yerr=e, fmt="o-", color=c, ms=4, capsize=2, lw=1,
                    label={"critical_code": "Critical, API/Claude Code", "major_code": "Major, API/Claude Code",
                           "major_app": "Major, claude.ai only (placebo)"}[t])
    ax.axhline(0, color="black", lw=.8); ax.axvline(-.5, color="grey", ls=":", lw=.8)
    ax.set_xlabel("Hours relative to incident hour"); ax.set_ylabel("% change in Claude-tagged commits")
    ax.set_title("Claude incidents and Claude Code-tagged commits on GitHub, Jun–Sep 2025", loc="left", fontsize=10)
    ax.legend(frameon=False, fontsize=7); ax.spines[["top", "right"]].set_visible(False)
    fig.text(.01, .005, "Date + hour-of-week FE, HAC 95% CIs. Data: GH Archive, status.claude.com. Nyx(ius) Labs.", fontsize=6, color="grey")
    fig.tight_layout(); fig.savefig(FIG / "fig2_event_time_full.png"); plt.close(fig)


if __name__ == "__main__":
    main()


GITHUB_PUSH_COMPONENTS = ("Git Operations", "API Requests", "Webhooks")


def github_incident_hours(ts):
    """Boolean mask: hour overlaps a GitHub incident touching Git operations, the API or webhooks (any impact).
    Used to check that Claude effects are not driven by coincident GitHub outages."""
    gh = incidents("github_incidents", drop_common=False)
    gh = gh[gh.components.str.contains("|".join(GITHUB_PUSH_COMPONENTS), regex=True)]
    x = exposure(ts, gh.assign(impact="major", code_scope=True))["major_code"].values
    return x > 0
