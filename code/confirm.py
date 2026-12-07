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


def event_figure(w, sub, ks=tuple(range(-3, 5)), n=500):
    """Descriptive: heavy users' gap by hour relative to incident onset, with permutation bands (not a test)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rng = np.random.default_rng(11)
    fe = w[["date", "how"]].reset_index(drop=True)
    y = P.residualize(pd.concat([w[["gap_claude_heavy"]].reset_index(drop=True), fe], axis=1), ["gap_claude_heavy"]).values[:, 0]

    def coefs(s_):
        L = pd.DataFrame(P.lag_matrix(w.ts, s_, ks), columns=[f"k{k}" for k in ks])
        Lr = P.residualize(pd.concat([L, fe], axis=1), list(L.columns)).values
        return np.linalg.lstsq(Lr, y, rcond=None)[0]

    actual = coefs(sub)
    nweeks = int((w.ts.max() - w.ts.min()).days // 7)
    weeks = np.array([k for k in range(-nweeks, nweeks + 1) if k != 0])
    draws = []
    for _ in range(n):
        p_ = sub.copy(); sh = pd.to_timedelta(rng.choice(weeks, len(p_)) * 7, unit="D")
        p_["start"] += sh; p_["end"] += sh
        p_ = p_[(p_.start >= w.ts.min()) & (p_.end <= w.ts.max())]
        draws.append(coefs(p_))
    draws = np.array(draws)
    lo, hi = np.percentile(draws, 2.5, axis=0), np.percentile(draws, 97.5, axis=0)
    pd.DataFrame({"rel_hour": ks, "effect_pct": 100 * actual, "placebo_lo_pct": 100 * lo, "placebo_hi_pct": 100 * hi}) \
        .to_csv(ROOT / "output/confirm_event_study.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.fill_between(ks, 100 * lo, 100 * hi, color="0.85", label="95% range, re-dated incidents")
    ax.axhline(0, color="0.4", lw=0.8); ax.axvline(-0.5, color="0.6", ls=":", lw=0.8)
    ax.plot(ks, 100 * actual, "o-", color="#b2182b", label="Heavy Claude users vs non-AI developers")
    ax.set_xlabel("Hours relative to incident start"); ax.set_ylabel("Pushes per developer, % difference")
    ax.set_title("Confirmation sample (Oct 2025 – Aug 2026): pushes around Claude incidents")
    ax.legend(frameon=False, loc="lower left"); fig.tight_layout()
    fig.savefig(ROOT / "figures/fig_confirm_event.png", dpi=200); plt.close(fig)


def main():
    g = pd.read_csv(os.environ.get("AO_COHORT_PANEL", ROOT / "data/derived/cohort_hour_panel.csv"), parse_dates=["ts"])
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
    # placebo draws of the primary test, for the paper's permutation figure (the primary test's own draws; no extra random numbers are drawn)
    pd.DataFrame({"actual": 100 * a, "draw": 100 * d}).to_csv(ROOT / "output/perm_draws_confirm.csv", index=False)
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
    # Added after the plan (robustness only): drop hours overlapping GitHub incidents (Git ops / API / webhooks)
    gh = F.github_incident_hours(w.ts)
    r(f"Drop {gh.sum()} hours with GitHub incidents (added after plan)", sub=main_sub, keep=~gh)
    L.append(P.run(w, "gap_claude_heavy", None, inc, "Leads -2,-1 jointly zero (Σb² ×10⁴)", lags=(-2, -1, 0, 1, 2, 3),
                   pick=(-2, -1), stat="joint", sub=main_sub))
    ALL = (-3, -2, -1, 0, 1, 2, 3, 4)
    L += ["", "## Post-hoc (added after seeing the primary result; not part of the plan)", "",
          "The event-time profile shows negative (individually insignificant) coefficients in the 1-3 hours before the "
          "posted incident start, consistent with status pages posting incidents after errors begin.", "",
          "| Specification | Effect | Placebo 95% range | Permutation p |", "|---|---|---|---|"]
    r("Lags 0+1, with leads -3..-1 and lags 2..4 in the model", lags=ALL, pick=(0, 1), sub=main_sub)
    r("Total, hours -3..+4 summed", lags=ALL, pick=ALL, sub=main_sub)
    r("Hours +2..+4 summed (catch-up)", lags=ALL, pick=(2, 3, 4), sub=main_sub)
    event_figure(w, main_sub)
    (ROOT / "output/results_confirmation.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
