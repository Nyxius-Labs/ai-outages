"""Developer-group design: within-hour gap between Claude users and non-AI developers.

y_h = log(pushes per member, Claude users) - log(pushes per member, controls), from output/group_hour_panel.csv.
The within-hour difference nets out anything that hits all GitHub developers (GitHub incidents, holidays, time of day).
Same regressors as analyze_full.py (incident exposure by severity x scope, leads/lags, Copilot incidents),
plus date FE and hour-of-week FE; Newey-West SE.
Placebo group: other-AI users (Copilot/Codex/Cursor trailers) vs controls.
"""
import pathlib
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import analyze_full as F

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT, FIG = ROOT / "output", ROOT / "figures"
KS = [-2, -1, 0, 1, 2, 3]


def main():
    g = pd.read_csv(ROOT / "data/derived/group_hour_panel.csv", parse_dates=["ts"])
    g["ts"] = pd.to_datetime(g.ts, utc=True)
    g["ppm"] = g.pushes / g.members
    w = g.pivot(index="ts", columns="group", values=["ppm", "members"]).reset_index()
    w.columns = ["ts"] + [f"{a}_{b}" for a, b in w.columns[1:]]
    w["gap_claude"] = np.log(w.ppm_claude_user) - np.log(w.ppm_control)
    w["gap_other"] = np.log(w.ppm_other_ai) - np.log(w.ppm_control)
    inc = F.incidents(); cop = F.incidents("copilot_incidents")
    X = F.exposure(w.ts, inc)
    X["copilot"] = F.exposure(w.ts, cop.assign(impact="major", code_scope=True))["major_code"]
    w = pd.concat([w, X], axis=1)
    w["date"] = w.ts.dt.strftime("%Y-%m-%d"); w["how"] = w.ts.dt.day_of_week * 24 + w.ts.dt.hour
    treat = [t for t in ["critical_code", "major_code", "minor_code", "critical_app", "major_app", "minor_app", "copilot"]
             if (w[t] > 0).sum() >= 3]
    terms = []
    for t in treat:
        for k in KS:
            n = f"{t}_L{k}".replace("-", "m"); w[n] = w[t].shift(k).fillna(0); terms.append(n)
    lines = ["# Developer-group design: results", "",
             f"Hours: {len(w)}. Mean classified members per hour: Claude users {w.members_claude_user.mean():,.0f}, "
             f"other-AI users {w.members_other_ai.mean():,.0f}, controls {w.members_control.mean():,.0f}.",
             "Outcome: log pushes per member (group) minus log pushes per member (controls), same hour. "
             "Coefficient × 100 ≈ % change in the gap for an hour fully covered. Date + hour-of-week FE, HAC(24).", ""]
    models = {}
    for y, lab in [("gap_claude", "Claude users vs controls"), ("gap_other", "Other-AI users vs controls (placebo group)")]:
        m = smf.ols(f"{y} ~ " + " + ".join(terms) + " + C(date) + C(how)", data=w).fit(
            cov_type="HAC", cov_kwds={"maxlags": 24})
        models[y] = m
        lines += [f"## {lab}", "", "| Treatment | Lead 2 | Lead 1 | Same hour | Lag 1 | Lag 2 | Lag 3 | Sum L0..L3 (SE) |",
                  "|---|---|---|---|---|---|---|---|"]
        for t in treat:
            cells = []
            for k in KS:
                n = f"{t}_L{k}".replace("-", "m"); b, se = m.params[n], m.bse[n]
                st = "**" if abs(b / se) > 1.96 else ""
                cells.append(f"{st}{100*b:+.1f} ({100*se:.1f}){st}")
            names = [f"{t}_L{k}" for k in [0, 1, 2, 3]]
            tt = m.t_test(" + ".join(names) + " = 0")
            cells.append(f"{100*np.squeeze(tt.effect).item():+.1f} ({100*np.squeeze(tt.sd).item():.1f})")
            lines.append(f"| {t} ({(w[t] > 0).sum()} h) | " + " | ".join(cells) + " |")
        lines.append("")
    (OUT / "results_groups.md").write_text("\n".join(lines))
    print("\n".join(lines))

    fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
    m = models["gap_claude"]
    for t, c, off in [("critical_code", "#d95f02", -.12), ("major_code", "#1b6ca8", 0), ("major_app", "grey", .12),
                      ("copilot", "#7570b3", .24)]:
        if t not in treat:
            continue
        b = [100 * m.params[f"{t}_L{k}".replace("-", "m")] for k in KS]
        e = [196 * m.bse[f"{t}_L{k}".replace("-", "m")] for k in KS]
        ax.errorbar(np.array(KS) + off, b, yerr=e, fmt="o-", ms=4, capsize=2, lw=1, color=c,
                    label={"critical_code": "Claude critical (API/Code)", "major_code": "Claude major (API/Code)",
                           "major_app": "Claude major, claude.ai only", "copilot": "GitHub Copilot incident"}[t])
    ax.axhline(0, color="black", lw=.8); ax.axvline(-.5, color="grey", ls=":", lw=.8)
    ax.set_xlabel("Hours relative to incident hour")
    ax.set_ylabel("% change: Claude users' pushes\nrelative to non-AI developers")
    ax.set_title("Do Claude outages slow down the developers who use it? (Jun–Sep 2025)", loc="left", fontsize=10)
    ax.legend(frameon=False, fontsize=7); ax.spines[["top", "right"]].set_visible(False)
    fig.text(.01, .005, "Within-hour gap, date + hour-of-week FE, HAC 95% CIs. GH Archive, status pages. Nyx(ius) Labs.",
             fontsize=6, color="grey")
    fig.tight_layout(); fig.savefig(FIG / "fig3_group_gap.png"); plt.close(fig)


if __name__ == "__main__":
    main()
