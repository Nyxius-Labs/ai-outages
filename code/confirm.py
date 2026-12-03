"""Confirmation sample: the pre-specified test in docs/confirmation_plan.md.

Frozen cohorts (classified 10 Sep - 8 Oct 2025), pushes followed 15 Oct 2025 - 15 Aug 2026.
Writes output/results_confirmation.md.
"""
import os
os.environ.setdefault("AO_START", "2025-10-15")
os.environ.setdefault("AO_END", "2026-08-16")
import pathlib
import numpy as np
import pandas as pd
import analyze_full as F
import permutation as P

ROOT = pathlib.Path(__file__).resolve().parent.parent


def holm(ps):
    order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj


def main():
    g = pd.read_csv(ROOT / "data/derived/cohort_hour_panel.csv", parse_dates=["ts"])
    g = F.in_window(g)
    cu = (g[g.group.isin(["claude_heavy", "claude_light"])].groupby("ts")[["members", "active", "pushes"]].sum()
          .reset_index().assign(group="claude_user"))
    g = pd.concat([g, cu], ignore_index=True)
    g["ppm"] = g.pushes / g.members
    w = g.pivot(index="ts", columns="group", values=["ppm", "members"]).reset_index()
    w.columns = ["ts"] + [f"{a}_{b}" for a, b in w.columns[1:]]
    n_all = len(w)
    _, bad = F.drop_bad_hours(F.hourly_series(keep_bad=True))
    w = w[~w.ts.isin(bad)].reset_index(drop=True)
    for grp in ["claude_heavy", "claude_light", "claude_user", "other_ai"]:
        w[f"gap_{grp}"] = np.log(w[f"ppm_{grp}"]) - np.log(w["ppm_control"])
    w["date"] = w.ts.dt.strftime("%Y-%m-%d"); w["how"] = w.ts.dt.day_of_week * 24 + w.ts.dt.hour

    inc = F.incidents()
    main_sub = P.treated(inc)
    third = inc[inc.name.str.contains("Google Cloud|GCP|AWS|Cloudflare|Azure|upstream provider", case=False, regex=True)]
    if len(third):
        main_sub = main_sub.drop(third.index, errors="ignore")
    n_h = (P.lag_matrix(w.ts, main_sub, (0,))[:, 0] > 0).sum()
    sizes = {k: int(w[f"members_{k}"].iloc[0]) for k in ["claude_heavy", "claude_light", "other_ai", "control"]}

    L = ["# Confirmation sample: pre-specified test (docs/confirmation_plan.md)", "",
         f"Outcome window {w.ts.min():%Y-%m-%d} to {w.ts.max():%Y-%m-%d}: {len(w)} hours used "
         f"({n_all - len(w)} under-recorded hours dropped). Frozen cohorts: " +
         ", ".join(f"{k} {v:,}" for k, v in sizes.items()) + ".",
         f"Treatment: {len(main_sub)} major/critical incidents touching the API or Claude Code ({n_h} exposed hours)." +
         (f" Excluded as third-party: {', '.join(third.name)}." if len(third) else " No third-party exclusions."),
         "Effect = lag 0 + lag 1, log points ×100; date + hour-of-week FE; 1,000 permutation re-datings.", "",
         "## Primary test", "", "| Outcome | Effect | Placebo 95% range | Permutation p |", "|---|---|---|---|"]
    a, d, p = P.run(w, "gap_claude_heavy", None, inc, "", sub=main_sub, raw=True)
    L.append(f"| Heavy Claude users' pushes vs controls | {100*a:+.1f}% | "
             f"[{100*np.percentile(d, 2.5):+.1f}, {100*np.percentile(d, 97.5):+.1f}] | {p:.3f} |")
    verdict = "CONFIRMED" if (p < 0.05 and a < 0) else "NOT CONFIRMED"
    L += ["", f"**Verdict: {verdict}** (rule: negative estimate and two-sided p < 0.05).", "",
          "## Secondary and placebo group (Holm-adjusted across these three)", "",
          "| Outcome | Effect | Placebo 95% range | Permutation p | Holm p |", "|---|---|---|---|---|"]
    sec = []
    for col, lab in [("gap_claude_user", "All Claude users' pushes vs controls"),
                     ("gap_claude_light", "Light Claude users' pushes vs controls"),
                     ("gap_other_ai", "Other-AI users' pushes vs controls (placebo)")]:
        sec.append((lab,) + P.run(w, col, None, inc, "", sub=main_sub, raw=True))
    adj = holm(np.array([s[3] for s in sec]))
    for (lab, a2, d2, p2), h in zip(sec, adj):
        L.append(f"| {lab} | {100*a2:+.1f}% | [{100*np.percentile(d2, 2.5):+.1f}, {100*np.percentile(d2, 97.5):+.1f}] | "
                 f"{p2:.3f} | {h:.3f} |")
    L += ["", "## Additional (heavy users' gap; not adjusted)", "",
          "| Specification | Effect | Placebo 95% range | Permutation p |", "|---|---|---|---|"]
    r = lambda lab, **kw: L.append(P.run(w, "gap_claude_heavy", None, inc, lab, **kw))
    r("Lags 0-3 summed (catch-up)", lags=(0, 1, 2, 3), sub=main_sub)
    r("Lag 0 only", lags=(0,), sub=main_sub)
    r("Critical only", sub=P.treated(inc, sev=("critical",)))
    r("Major only", sub=P.treated(inc, sev=("major",)))
    r("Placebo treatment: major/critical claude.ai-only incidents", sub=P.treated(inc, scope="app"))
    cop = F.incidents("copilot_incidents").assign(impact="major", code_scope=True)
    r("Cross-placebo: GitHub Copilot incidents", sub=cop)
    L.append(P.run(w, "gap_claude_heavy", None, inc, "Leads -2,-1 jointly zero (Σb² ×10⁴)", lags=(-2, -1, 0, 1, 2, 3),
                   pick=(-2, -1), stat="joint", sub=main_sub))
    (ROOT / "output/results_confirmation.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
