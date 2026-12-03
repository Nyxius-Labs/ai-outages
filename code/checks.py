"""Further checks on the main 2025 estimate (added after the main results; not part of any plan).

1. Re-dating only to weeks that keep the incident inside the sample. The default permutation (permutation.py) draws a
   week shift from the full range and drops placebo incidents that fall outside the sample, so a placebo draw has
   fewer incidents than the actual estimate. This version draws, for each incident, only among the shifts that keep it
   inside, so every draw has all incidents.
2. The main estimate without the control for log listed commits.
3. How many re-dated incidents the default permutation keeps, on average.

Writes output/results_checks.md. Own random seed, so it does not change any other result.
"""
import pathlib
import numpy as np
import pandas as pd
import analyze_full as F
import permutation as P

ROOT = pathlib.Path(__file__).resolve().parent.parent
P.rng = np.random.default_rng(20261203)


def main():
    s = F.hourly_series()
    s["date"] = s.ts.dt.strftime("%Y-%m-%d"); s["how"] = s.ts.dt.day_of_week * 24 + s.ts.dt.hour
    s["y"] = np.log1p(s.claude); s["l_listed"] = np.log1p(s.listed)
    inc = F.incidents(); sub = P.treated(inc)
    L = ["# Further checks on the main estimate (added after the main results)", "",
         "| Check | Effect | Placebo 95% range | Permutation p |", "|---|---|---|---|"]
    L.append(P.run(s, "y", "l_listed", inc, "Re-dated only within the sample", valid_weeks=True))
    L.append(P.run(s, "y", None, inc, "No control for listed commits"))
    from groups_io import load_wide
    w = load_wide(ROOT / "data/derived/group_hour_panel.csv")
    L.append(P.run(w, "gap_claude_heavy", None, inc, "Heavy users' pushes, re-dated only within the sample",
                   valid_weeks=True))
    # share of re-dated incidents that the default permutation keeps
    ts = s.ts
    nweeks = int((ts.max() - ts.min()).days // 7)
    weeks = np.array([k for k in range(-nweeks, nweeks + 1) if k != 0])
    r = np.random.default_rng(1)
    kept = []
    for _ in range(1000):
        sh = pd.to_timedelta(r.choice(weeks, len(sub)) * 7, unit="D")
        kept.append(((sub.start + sh >= ts.min()) & (sub.end + sh <= ts.max())).sum())
    L += ["", f"Default permutation: on average {np.mean(kept):.1f} of {len(sub)} re-dated incidents fall inside the sample."]
    (ROOT / "output/results_checks.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
