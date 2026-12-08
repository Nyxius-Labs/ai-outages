"""Dependence ratio (added 2026-12-08 for the reframed paper; NOT part of the registered plan; no new outcome data).

The ratio compares the push loss of heavy Claude Code users during incidents with the loss that would follow if they
lost only the work Claude does for them (the replacement benchmark):

    R = rho / (tau * pi)

rho : heavy users' pushes relative to unmarked developers, incident hour + next hour (log points).
      Main version: the registered 2025-26 estimate (saved draws, output/perm_draws_confirm.csv).
      2025 version: the same gap in Jun-Sep 2025 (recomputed here with the same re-datings as pi).
pi  : heavy users' Claude-tagged commits per member, incident hour + next hour, Jun-Sep 2025 (recomputed here).
tau : tagged share of heavy users' commits, Jun-Sep 2025: by count (all tagged / all commits) and mean of hourly shares.
R = 1: only the AI's share is lost. R > 1: other work stops too. R < 1: work is replaced within the two hours.

Uncertainty, three ways, all from permutation draws (placebo re-datings, as in the paper):
 1. Delta method with the placebo standard deviations as standard errors.
 2. Fieller interval with the same standard errors.
 3. Permutation test inversion: R0 is kept if b - R0*tau*pi is not rejected at 5% against the placebo draws of
    the same combination (b* - R0*tau*pi*). For the main version b* (2025-26) and pi* (2025) come from different
    periods and are independent; for the 2025 version rho* and pi* share each re-dating.
tau is treated as known (it is a mean over ~2,900 hours of counts).

Run: PYTHONPATH=~/economics/pilots/.pylib python3 code/dependence_ratio.py
Writes output/results_dependence.md, output/dependence_draws.csv and output/tex/numbers_dependence.tex.
"""
import os
os.environ["AO_START"], os.environ["AO_END"] = "2025-06-01", "2025-10-01"
import pathlib
import numpy as np
import pandas as pd
import analyze_full as F
import permutation as P
from groups_io import load_wide

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
SEED = int(os.environ.get("AO_SEED", 20261209))
NDRAW = int(os.environ.get("AO_NDRAW", 1000))
GRID = np.round(np.arange(-20, 60.0001, 0.01), 2)


def paired_draws(w, cols, inc, n, rng):
    """Actual sums of lag 0+1 coefficients for each outcome in `cols`, and n placebo draws using the SAME re-dating
    for every outcome (same procedure as permutation.run: weekly shifts, incidents landing outside dropped)."""
    w = w.reset_index(drop=True)
    keep = np.isfinite(w[cols].values).all(axis=1)
    fe = w.loc[keep, ["date", "how"]].reset_index(drop=True)
    Y = P.residualize(pd.concat([w.loc[keep, cols].reset_index(drop=True), fe], axis=1), cols).values
    ts = w.ts

    def est(s_):
        L = P.lag_matrix(ts, s_, (0, 1))[keep]
        Ld = pd.DataFrame(L, columns=["l0", "l1"])
        Lr = P.residualize(pd.concat([Ld, fe], axis=1), ["l0", "l1"]).values
        return np.linalg.lstsq(Lr, Y, rcond=None)[0].sum(axis=0)

    sub = P.treated(inc)
    act = est(sub)
    nweeks = int((ts.max() - ts.min()).days // 7)
    weeks = np.array([k for k in range(-nweeks, nweeks + 1) if k != 0])
    lo, hi = ts.min(), ts.max()
    D = []
    for _ in range(n):
        shift = pd.to_timedelta(rng.choice(weeks, len(sub)) * 7, unit="D")
        p = sub.copy(); p["start"] = p.start + shift; p["end"] = p.end + shift
        D.append(est(p[(p.start >= lo) & (p.end <= hi)]))
    return 100 * act, 100 * np.array(D)


def fieller(a, sa, b, sb, z=1.96):
    """95% Fieller set for a/b with independent a, b. Returns a description string and (lo, hi) or None."""
    disc_b = b * b - z * z * sb * sb
    if disc_b > 0:   # denominator significantly away from zero: bounded interval
        r = a / b
        half = z * np.sqrt(sa * sa + r * r * sb * sb - z * z * sa * sa * sb * sb / (b * b)) / (abs(b) * (1 - z * z * sb * sb / (b * b)))
        c = r / (1 - z * z * sb * sb / (b * b))
        return "bounded", (c - half, c + half)
    q = a * a * sb * sb + b * b * sa * sa - z * z * sa * sa * sb * sb
    return ("two rays (unbounded)" if q > 0 else "whole real line"), None


def inversion(a, da, b, db):
    """Permutation test inversion for R0: keep R0 if |a - R0 b| is below its placebo distribution's 5% tail."""
    kept = []
    for r0 in GRID:
        t = a - r0 * b
        d = da - r0 * db
        if np.mean(np.abs(d) >= abs(t)) >= 0.05:
            kept.append(r0)
    return np.array(kept)


def describe(kept):
    if len(kept) == 0:
        return "empty", np.nan, np.nan
    gaps = np.where(np.diff(kept) > 0.0101)[0]
    lo, hi = kept.min(), kept.max()
    s = f"[{lo:.1f}, {hi:.1f}]"
    if len(gaps):
        s = " U ".join(f"[{seg.min():.1f}, {seg.max():.1f}]" for seg in np.split(kept, gaps + 1))
    if hi >= GRID.max() - 0.01:
        s += f" (reaches the top of the grid, {GRID.max():.0f}: unbounded above)"
    if lo <= GRID.min() + 0.01:
        s += f" (reaches the bottom of the grid, {GRID.min():.0f})"
    return s, lo, hi


def main():
    rng = np.random.default_rng(SEED)
    inc = F.incidents()
    w = load_wide(ROOT / "data/derived/group_hour_panel.csv")
    (pi, rho25), D = paired_draws(w, ["fs_claude_heavy", "gap_claude_heavy"], inc, NDRAW, rng)
    dpi, drho25 = D[:, 0], D[:, 1]

    g = F.in_window(pd.read_csv(ROOT / "data/derived/group_hour_panel.csv", parse_dates=["ts"]))
    hh = g[g.group == "claude_heavy"]
    tau_w = float(hh.claude_commits.sum() / hh.commits.sum())
    tau_m = float((hh.claude_commits / hh.commits.clip(lower=1)).mean())

    # Tool share of the registered (frozen) cohort, from its classification window (10 Sep - 8 Oct 2025);
    # account-level file built by code/build_actor_panel.py (gitignored)
    ac = pd.read_csv(ROOT / "data/derived/actor_class.csv")
    hv = ac[ac.group == "claude_heavy"]
    tau_c = float(hv.tagged.sum() / hv.commits.sum())
    tau_cu = float((hv.tagged / hv.commits.clip(lower=1)).mean())

    # pi differenced against unmarked developers' commits per member (as rtCTag in audit_round3.py), same re-datings
    W = {v: g.pivot(index="ts", columns="group", values=v) for v in ["commits", "claude_commits", "members"]}
    H, C = "claude_heavy", "control"
    sd_ = pd.DataFrame({"ts": W["commits"].index})
    sd_["tag"] = (np.log((W["claude_commits"][H] / W["members"][H]).values + 1 / W["members"][H].values)
                  - np.log((W["commits"][C] / W["members"][C]).values))
    _, bad = F.drop_bad_hours(F.hourly_series(keep_bad=True))
    sd_ = sd_[~sd_.ts.isin(bad)]
    sd_ = sd_[np.isfinite(sd_.tag)].reset_index(drop=True)
    sd_["date"] = sd_.ts.dt.strftime("%Y-%m-%d"); sd_["how"] = sd_.ts.dt.day_of_week * 24 + sd_.ts.dt.hour
    (pid,), Dd = paired_draws(sd_, ["tag"], inc, NDRAW, np.random.default_rng(SEED + 2))
    dpid = Dd[:, 0]

    conf = pd.read_csv(OUT / "perm_draws_confirm.csv")
    b, db = float(conf.actual.iloc[0]), conf.draw.values[:NDRAW]   # 1000 registered draws; truncated only in test runs
    pd.DataFrame({"pi_draw": dpi, "rho2025_draw": drho25, "conf_draw": db}).to_csv(OUT / "dependence_draws.csv", index=False)

    p_pi = float(np.mean(np.abs(dpi) >= abs(pi)))
    p_rho = float(np.mean(np.abs(drho25) >= abs(rho25)))
    s_pi, s_b, s_rho = dpi.std(ddof=1), db.std(ddof=1), drho25.std(ddof=1)
    L = ["# Dependence ratio (2026-12-08; added for the reframed paper; not part of the registered plan)", "",
         f"Seed {SEED}, {NDRAW} re-datings for the 2025 terms; the 2025-26 term uses the saved registered draws.", "",
         f"- pi (2025 heavy users' tagged commits per member, hours 0+1): {pi:.2f} log points; this run's permutation p = {p_pi:.3f}; placebo SD {s_pi:.2f}",
         f"- rho 2025 (heavy users' push gap, hours 0+1): {rho25:.2f}; p = {p_rho:.3f}; placebo SD {s_rho:.2f}; corr(rho*, pi*) = {np.corrcoef(dpi, drho25)[0,1]:.2f}",
         f"- b 2025-26 (registered estimate): {b:.2f}; placebo SD {s_b:.2f}",
         f"- tau by count {tau_w:.4f}; mean of hourly shares {tau_m:.4f}",
         f"- registered cohort (classification window): tau by count {tau_c:.4f}; mean of per-user shares {tau_cu:.4f} "
         "(the per-user mean does not match the outcome, which is log mean pushes per member)",
         f"- pi differenced against unmarked developers' commits: {pid:.2f}; p = {np.mean(np.abs(dpid) >= abs(pid)):.3f}", ""]
    M = {}
    rows = [("Main: 2025-26 loss, tau by count", "Main", b, db, tau_w, s_b, False, pi, dpi),
            ("Main: 2025-26 loss, tau mean of hourly shares", "MainM", b, db, tau_m, s_b, False, pi, dpi),
            ("2025 only: 2025 loss, tau by count", "Early", rho25, drho25, tau_w, s_rho, True, pi, dpi),
            ("2025 only: 2025 loss, tau mean of hourly shares", "EarlyM", rho25, drho25, tau_m, s_rho, True, pi, dpi),
            ("Main loss, tau of the registered cohort by count", "Coh", b, db, tau_c, s_b, False, pi, dpi),
            ("Main loss, tau of the registered cohort, mean of per-user shares", "CohU", b, db, tau_cu, s_b, False, pi, dpi),
            ("Main loss, tau by count, pi differenced against unmarked", "Diff", b, db, tau_w, s_b, False, pid, dpid)]
    L += ["| Version | Benchmark tau*pi | Ratio R | Delta-method 95% | Fieller 95% | Permutation inversion 95% | p(R=1) |",
          "|---|---|---|---|---|---|---|"]
    s_pi0 = s_pi
    for lab, key, a, da, tau, sa, paired, pi, dpi in rows:
        s_pi = dpi.std(ddof=1)
        bench = tau * pi
        R = a / bench
        sb = tau * s_pi
        if paired:
            cov = np.cov(da, tau * dpi)[0, 1]
            se_r = abs(R) * np.sqrt((sa / a) ** 2 + (sb / bench) ** 2 - 2 * cov / (a * bench))
        else:
            se_r = abs(R) * np.sqrt((sa / a) ** 2 + (sb / bench) ** 2)
        fk, fint = fieller(a, sa, bench, sb)
        fs = f"[{fint[0]:.1f}, {fint[1]:.1f}]" if fint else fk
        dbench = tau * dpi if paired else tau * np.random.default_rng(SEED + 1).permutation(dpi)
        kept = inversion(a, da, bench, dbench)
        ks, _, khi = describe(kept)
        seg = [x for x in np.split(kept, np.where(np.diff(kept) > 0.0101)[0] + 1) if x.min() <= R <= x.max()]
        klo = seg[0].min() if seg else np.nan   # lower end of the kept segment that contains the point estimate
        p1 = float(np.mean(np.abs(da - dbench) >= abs(a - bench)))
        L.append(f"| {lab} | {bench:.2f} | {R:.2f} | [{R-1.96*se_r:.1f}, {R+1.96*se_r:.1f}] | {fs} | {ks} | {p1:.3f} |")
        M.update({f"dr{key}": f"{R:.1f}", f"dr{key}Bench": f"{abs(bench):.1f}", f"dr{key}DLo": f"{R-1.96*se_r:.1f}",
                  f"dr{key}DHi": f"{R+1.96*se_r:.1f}", f"dr{key}PLo": f"{klo:.1f}", f"dr{key}POne": f"{p1:.3f}",
                  f"dr{key}Bounded": "yes" if khi < GRID.max() - 0.01 else "no"})
        if khi < GRID.max() - 0.01:
            M[f"dr{key}PHi"] = f"{khi:.1f}"
    pi, dpi, s_pi = rows[0][7], rows[0][8], s_pi0
    # Draw sensitivity of the main by-count test of R = 1: new 2025 re-datings with other seeds (registered draws fixed)
    sens = []
    for sd in (11, 22, 33):
        (_, _), D2 = paired_draws(w, ["fs_claude_heavy", "gap_claude_heavy"], inc, NDRAW, np.random.default_rng(sd))
        d2 = tau_w * np.random.default_rng(SEED + 1).permutation(D2[:, 0])
        sens.append((sd, float(np.mean(np.abs(db - d2) >= abs(b - tau_w * pi)))))
    L += ["", "Draw sensitivity, main version by count, p(R=1) with 2025 re-datings from other seeds: " +
          ", ".join(f"seed {sd}: {p:.3f}" for sd, p in sens)]
    M.update(drSensLo=f"{min(p for _, p in sens):.3f}", drSensHi=f"{max(p for _, p in sens):.3f}")
    M.update(drPi=f"{pi:.1f}", drPiP=f"{p_pi:.3f}", drTauW=f"{tau_w:.2f}", drTauM=f"{tau_m:.2f}",
             drTauC=f"{tau_c:.2f}", drTauCU=f"{tau_cu:.2f}", drPiD=f"{pid:.1f}")
    L += ["", "R = 1 is the replacement benchmark (only the AI's share is lost). p(R=1) tests b - tau*pi = 0 against the "
          "placebo draws of the same combination. Inversion grid: R0 from -20 to 60 in steps of 0.01.", ""]
    (OUT / "results_dependence.md").write_text("\n".join(L) + "\n")
    (OUT / "tex/numbers_dependence.tex").write_text(
        "% Auto-generated by code/dependence_ratio.py (2026-12-08). Do not edit by hand.\n" +
        "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
    print("\n".join(L))


if __name__ == "__main__":
    main()
