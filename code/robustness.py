"""Robustness and specification checks for the pooled design, all with permutation inference.

Writes output/results_robustness{TAG}.md. Rows:
  joint test of leads; alternative effect windows; drop the 25 Jul 2025 incident cluster; weekdays only;
  US vs non-US working hours; severity splits; scope placebo (claude.ai-only incidents); Copilot incidents;
  leave-one-incident-out range (no permutation).
"""
import pathlib
import numpy as np
import pandas as pd
import analyze_full as F
import permutation as P

ROOT = pathlib.Path(__file__).resolve().parent.parent
N = 500
ALL = (-2, -1, 0, 1, 2, 3)


def main():
    s = F.hourly_series()
    s["date"] = s.ts.dt.strftime("%Y-%m-%d"); s["how"] = s.ts.dt.day_of_week * 24 + s.ts.dt.hour
    s["y"] = np.log1p(s.claude); s["l_listed"] = np.log1p(s.listed)
    inc = F.incidents(); main_sub = P.treated(inc)
    head = ["| Specification | Effect | Placebo 95% range | Permutation p |", "|---|---|---|---|"]
    L = ["# Robustness: log Claude-trailer commits", "",
         f"Sample {s.ts.min():%Y-%m-%d} to {s.ts.max():%Y-%m-%d}; {len(main_sub)} pooled incidents; {N} permutation draws per row. "
         "Unless noted: effect = lag 0 + lag 1, treatment = major/critical incidents touching the API or Claude Code.", ""] + head
    r = lambda lab, **kw: L.append(P.run(s, "y", "l_listed", inc, lab, n=N, **kw))
    r("Main (lags 0+1)")
    r("Lag 0 only", lags=(0,))
    r("Lags 0-3 summed (incl. catch-up)", lags=(0, 1, 2, 3))
    r("Leads -2,-1 summed, lags in model", lags=ALL, pick=(-2, -1))
    r("Lags 0+1, with leads -2..-1 and lags 2..3 in model", lags=ALL, pick=(0, 1))
    jul25 = main_sub[main_sub.start.dt.strftime("%Y-%m-%d") == "2025-07-25"]
    r(f"Drop 25 Jul 2025 cluster ({len(jul25)} incidents)", sub=main_sub.drop(jul25.index),
      keep=(s.date != "2025-07-25").values)
    r("Weekdays only", keep=(s.ts.dt.day_of_week < 5).values)
    us = s.ts.dt.hour.between(13, 23) & (s.ts.dt.day_of_week < 5)
    r("US working hours (13-23 UTC, Mon-Fri)", keep=us.values)
    r("Other hours", keep=(~us).values)
    r("Critical only", sub=P.treated(inc, sev=("critical",)))
    r("Major only", sub=P.treated(inc, sev=("major",)))
    r("Minor (API/Claude Code)", sub=P.treated(inc, sev=("minor",)))
    r("Placebo: major/critical claude.ai-only incidents", sub=P.treated(inc, scope="app"))
    cop = F.incidents("copilot_incidents").assign(impact="major", code_scope=True)
    r("Cross-placebo: GitHub Copilot incidents", sub=cop)
    gh = F.github_incident_hours(s.ts)
    r(f"Drop {gh.sum()} hours with GitHub incidents (Git ops/API/webhooks)", keep=~gh)
    L += ["", "## Joint test of leads", "", "| Test | Statistic (Σb², ×10⁴) | Placebo 95th pct | Permutation p |", "|---|---|---|---|"]
    L.append(P.run(s, "y", "l_listed", inc, "Leads -2 and -1 jointly zero", lags=ALL, pick=(-2, -1), stat="joint", n=N))
    # leave-one-incident-out
    eff = []
    for i in main_sub.index:
        a, _, _ = P.run(s, "y", "l_listed", inc, "", sub=main_sub.drop(i), n=1, raw=True)
        eff.append((100 * a, main_sub.loc[i, "name"], main_sub.loc[i, "start"]))
    eff.sort()
    L += ["", "## Leave one incident out (lags 0+1, no permutation)", "",
          f"Range of estimates: {eff[0][0]:+.1f} to {eff[-1][0]:+.1f}.",
          f"Most negative when dropping: {eff[0][1]} ({eff[0][2]:%Y-%m-%d}); "
          f"least negative when dropping: {eff[-1][1]} ({eff[-1][2]:%Y-%m-%d})."]
    (ROOT / f"output/results_robustness{F.TAG}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
