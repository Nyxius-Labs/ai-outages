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

Versions: pi from Jun-Sep 2025 (main), Feb-Sep 2025 (unweighted and weighted by group size, as in tab_groups), or
Jun-Sep differenced against unmarked developers' commits; tau from the 2025 rolling heavy group (by count, mean of
hourly shares) or from the registered cohort's classification window (by count, mean of per-user shares).
Revised 2026-12-08 after Skeptic A: all pairs of independent draws; Feb-Sep and weighted pi; capped-push and
activity point ratios; Fieller endpoints; a variance-inflation check.

Uncertainty, all from permutation draws (placebo re-datings, as in the paper):
 1. Delta method with the placebo standard deviations as standard errors (shown only to say why it misleads).
 2. Fieller set with the same standard errors (and with the numerator SD raised to the hour-shift SD, 4.4).
 3. Permutation test inversion: R0 is kept if b - R0*tau*pi is not rejected at 5% against the placebo draws of
    the same combination (b* - R0*tau*pi*). When b* (2025-26) and pi* (2025) come from different periods they are
    independent and every one of the 1,000 x 1,000 pairs is used; when both come from 2025 they share each re-dating.
tau is treated as known (it is a mean over thousands of hours of counts).

Run: PYTHONPATH=~/economics/pilots/.pylib python3 code/dependence_ratio.py
Writes output/results_dependence.md, output/dependence_draws.csv and output/tex/numbers_dependence.tex.
"""
import os
os.environ["AO_START"], os.environ["AO_END"] = "2025-06-01", "2025-10-01"
import importlib
import pathlib
import re
import numpy as np
import pandas as pd
import analyze_full as F
import permutation as P
import groups_io

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
SEED = int(os.environ.get("AO_SEED", 20261209))
NDRAW = int(os.environ.get("AO_NDRAW", 1000))
GRID = np.unique(np.round(np.concatenate([np.arange(-20, -3, 0.25), np.arange(-3, 15, 0.01), np.arange(15, 60.001, 0.25)]), 2))
TOP = GRID.max()


def paired_draws(w, cols, inc, n, rng, weight=None):
    """Actual sums of lag 0+1 coefficients for each outcome in `cols`, and n placebo draws using the SAME re-dating
    for every outcome (same procedure as permutation.run: weekly shifts, incidents landing outside dropped).
    weight: column of precision weights (WLS by weighted demeaning and sqrt-weighted least squares, as permutation.run)."""
    w = w.reset_index(drop=True)
    keep = np.isfinite(w[cols].values).all(axis=1)
    fe = w.loc[keep, ["date", "how"]].reset_index(drop=True)
    wt = w.loc[keep, weight].values.astype(float) if weight else None
    sw = np.sqrt(wt)[:, None] if weight else 1.0
    Y = P.residualize(pd.concat([w.loc[keep, cols].reset_index(drop=True), fe], axis=1), cols, w=wt).values * sw
    ts = w.ts

    def est(s_):
        L = P.lag_matrix(ts, s_, (0, 1))[keep]
        Ld = pd.DataFrame(L, columns=["l0", "l1"])
        Lr = P.residualize(pd.concat([Ld, fe], axis=1), ["l0", "l1"], w=wt).values * sw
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
    """95% Fieller set {R: (a - R b)^2 <= z^2 (sa^2 + R^2 sb^2)} for independent a, b. Returns a string."""
    A, B, C = b * b - z * z * sb * sb, -2 * a * b, a * a - z * z * sa * sa
    disc = B * B - 4 * A * C
    if disc < 0:
        return "whole real line" if A < 0 else "empty"
    r1, r2 = sorted([(-B - np.sqrt(disc)) / (2 * A), (-B + np.sqrt(disc)) / (2 * A)])
    return f"[{r1:.2f}, {r2:.2f}]" if A > 0 else f"(-inf, {r1:.2f}] U [{r2:.2f}, inf)"


def pval(a, da, b, db, r0, paired):
    t = abs(a - r0 * b)
    if paired:
        return float(np.mean(np.abs(da - r0 * db) >= t))
    return float(np.mean(np.abs(da[:, None] - r0 * db[None, :]) >= t))   # all 1,000 x 1,000 pairs


def inversion(a, da, b, db, paired):
    return np.array([pval(a, da, b, db, r0, paired) >= 0.05 for r0 in GRID])


def segment(mask, R):
    """Kept segment of the grid that contains R (or the nearest kept point): (lo, hi, unbounded_above)."""
    if not mask.any():
        return np.nan, np.nan, False
    i = int(np.argmin(np.abs(GRID - R)))
    if not mask[i]:
        return np.nan, np.nan, False
    j, k = i, i
    while j > 0 and mask[j - 1]:
        j -= 1
    while k < len(GRID) - 1 and mask[k + 1]:
        k += 1
    return GRID[j], GRID[k], k == len(GRID) - 1


def describe(mask):
    segs, i = [], 0
    while i < len(GRID):
        if mask[i]:
            j = i
            while j < len(GRID) - 1 and mask[j + 1]:
                j += 1
            segs.append((GRID[i], GRID[j]))
            i = j + 1
        else:
            i += 1
    out = " U ".join(f"[{'-inf' if a <= GRID.min() else f'{a:.2f}'}, {'inf' if b >= TOP else f'{b:.2f}'}]" for a, b in segs)
    return out or "empty"


def heavy_share(g):
    hh = g[g.group == "claude_heavy"]
    return float(hh.claude_commits.sum() / hh.commits.sum()), float((hh.claude_commits / hh.commits.clip(lower=1)).mean())


def macro(name, path):
    return float(re.search(r"\\newcommand\{\\" + name + r"\}\{([-+\d.]+)\}", (ROOT / path).read_text()).group(1))


def main():
    rng = np.random.default_rng(SEED)
    inc = F.incidents()
    gp = ROOT / "data/derived/group_hour_panel.csv"
    w = groups_io.load_wide(gp)
    (pi, rho25), D = paired_draws(w, ["fs_claude_heavy", "gap_claude_heavy"], inc, NDRAW, rng)
    dpi, drho25 = D[:, 0], D[:, 1]
    g = F.in_window(pd.read_csv(gp, parse_dates=["ts"]))
    tau_w, tau_m = heavy_share(g)

    # pi differenced against unmarked developers' commits per member (as rtCTag in audit_round3.py)
    W = {v: g.pivot(index="ts", columns="group", values=v) for v in ["commits", "claude_commits", "members"]}
    H, C = "claude_heavy", "control"
    sd_ = pd.DataFrame({"ts": W["commits"].index})
    with np.errstate(divide="ignore"):
        sd_["tag"] = (np.log((W["claude_commits"][H] / W["members"][H]).values + 1 / W["members"][H].values)
                      - np.log((W["commits"][C] / W["members"][C]).values))
    _, bad = F.drop_bad_hours(F.hourly_series(keep_bad=True))
    sd_ = sd_[~sd_.ts.isin(bad)]
    sd_ = sd_[np.isfinite(sd_.tag)].reset_index(drop=True)
    sd_["date"] = sd_.ts.dt.strftime("%Y-%m-%d"); sd_["how"] = sd_.ts.dt.day_of_week * 24 + sd_.ts.dt.hour
    (pid,), Dd = paired_draws(sd_, ["tag"], inc, NDRAW, np.random.default_rng(SEED + 2))
    dpid = Dd[:, 0]

    # Tool share of the registered (frozen) cohort, from its classification window (10 Sep - 8 Oct 2025);
    # account-level file built by code/build_actor_panel.py (gitignored)
    ac = pd.read_csv(ROOT / "data/derived/actor_class.csv")
    hv = ac[ac.group == "claude_heavy"]
    tau_c = float(hv.tagged.sum() / hv.commits.sum())
    tau_cu = float((hv.tagged / hv.commits.clip(lower=1)).mean())
    tau_cp = float(((hv.tagged / hv.commits.clip(lower=1)) * hv.pushes).sum() / hv.pushes.sum())   # weighted by pushes

    # Longer 2025 sample (24 Feb - 30 Sep 2025), unweighted and weighted by lagged group size (as tab_groups)
    os.environ["AO_START"] = "2025-02-24"
    importlib.reload(F); importlib.reload(P)
    inc_x = F.incidents()
    wx = groups_io.load_wide(gp)
    wx["w_heavy"] = wx["members_claude_heavy"].clip(lower=1)
    (pix,), Dx = paired_draws(wx, ["fs_claude_heavy"], inc_x, NDRAW, np.random.default_rng(SEED + 3))
    (pixw,), Dxw = paired_draws(wx, ["fs_claude_heavy"], inc_x, NDRAW, np.random.default_rng(SEED + 4), weight="w_heavy")
    dpix, dpixw = Dx[:, 0], Dxw[:, 0]
    tau_xw, tau_xm = heavy_share(F.in_window(pd.read_csv(gp, parse_dates=["ts"])))

    conf = pd.read_csv(OUT / "perm_draws_confirm.csv")
    b, db = float(conf.actual.iloc[0]), conf.draw.values[:NDRAW]   # 1000 registered draws; truncated only in test runs
    pd.DataFrame({"pi_draw": dpi, "rho2025_draw": drho25, "conf_draw": db, "pi_diff_draw": dpid,
                  "pi_febsep_draw": dpix, "pi_febsep_wls_draw": dpixw}).to_csv(OUT / "dependence_draws.csv", index=False)

    pv = lambda a, d: float(np.mean(np.abs(d) >= abs(a)))
    s_b = db.std(ddof=1)
    sd_shift = macro("rtSDPlain", "paper/numbers_round3.tex")
    L = ["# Dependence ratio (2026-12-08; added for the reframed paper; not part of the registered plan)", "",
         f"Seed {SEED}, {NDRAW} re-datings for each 2025 term; the 2025-26 term uses the saved registered draws.", "",
         "## Inputs (log points x100; p from this run's re-datings)", "",
         f"- b, registered 2025-26 push drop: {b:.2f}; placebo SD {s_b:.2f}; hour-shift SD {sd_shift}",
         f"- pi Jun-Sep 2025: {pi:.2f}; p = {pv(pi, dpi):.3f}; SD {dpi.std(ddof=1):.2f}",
         f"- pi Jun-Sep differenced against unmarked developers' commits: {pid:.2f}; p = {pv(pid, dpid):.3f}; SD {dpid.std(ddof=1):.2f}",
         f"- pi Feb-Sep 2025: {pix:.2f}; p = {pv(pix, dpix):.3f}; SD {dpix.std(ddof=1):.2f}",
         f"- pi Feb-Sep 2025, weighted by group size: {pixw:.2f}; p = {pv(pixw, dpixw):.3f}; SD {dpixw.std(ddof=1):.2f}",
         f"- rho Jun-Sep 2025 (push gap): {rho25:.2f}; p = {pv(rho25, drho25):.3f}; SD {drho25.std(ddof=1):.2f}; corr with pi* {np.corrcoef(dpi, drho25)[0, 1]:.2f}",
         f"- tau Jun-Sep: by count {tau_w:.4f}, mean of hourly shares {tau_m:.4f}; Feb-Sep: {tau_xw:.4f}, {tau_xm:.4f}",
         f"- tau registered cohort (10 Sep - 8 Oct 2025): by count {tau_c:.4f}; mean of per-user shares {tau_cu:.4f} "
         "(the per-user mean does not match the outcome, log mean pushes per member, which weights developers by pushes); "
         f"per-user shares weighted by pushes {tau_cp:.4f}", ""]
    M = dict(drPi=f"{pi:.1f}", drPiP=f"{pv(pi, dpi):.3f}", drTauW=f"{tau_w:.2f}", drTauM=f"{tau_m:.2f}",
             drTauC=f"{tau_c:.2f}", drTauCU=f"{tau_cu:.2f}", drTauCP=f"{tau_cp:.2f}", drPiD=f"{pid:.1f}", drPiDP=f"{pv(pid, dpid):.3f}",
             drPiX=f"{pix:.1f}", drPiXP=f"{pv(pix, dpix):.3f}", drPiXW=f"{pixw:.1f}", drPiXWP=f"{pv(pixw, dpixw):.3f}",
             drTauXW=f"{tau_xw:.2f}", drTauXM=f"{tau_xm:.2f}")
    rows = [  # label, key, numerator, its draws, tau, pi, pi draws, paired
        ("Registered drop; pi Jun-Sep; tau Jun-Sep by count (main)", "Main", b, db, tau_w, pi, dpi, False),
        ("Registered drop; pi Jun-Sep; tau Jun-Sep mean of hourly shares", "MainM", b, db, tau_m, pi, dpi, False),
        ("Registered drop; pi Jun-Sep; tau registered cohort by count", "Coh", b, db, tau_c, pi, dpi, False),
        ("Registered drop; pi Jun-Sep; tau registered cohort, mean of per-user shares (mismatched)", "CohU", b, db, tau_cu, pi, dpi, False),
        ("Registered drop; pi Jun-Sep; tau registered cohort, per-user shares weighted by pushes", "CohP", b, db, tau_cp, pi, dpi, False),
        ("Registered drop; pi Jun-Sep differenced; tau Jun-Sep by count", "Diff", b, db, tau_w, pid, dpid, False),
        ("Registered drop; pi Feb-Sep; tau Feb-Sep by count", "Ext", b, db, tau_xw, pix, dpix, False),
        ("Registered drop; pi Feb-Sep; tau Feb-Sep mean of hourly shares", "ExtM", b, db, tau_xm, pix, dpix, False),
        ("Registered drop; pi Feb-Sep weighted; tau Feb-Sep by count", "ExtW", b, db, tau_xw, pixw, dpixw, False),
        ("Jun-Sep 2025 push drop; pi Jun-Sep; tau Jun-Sep by count", "Early", rho25, drho25, tau_w, pi, dpi, True),
        ("Jun-Sep 2025 push drop; pi Jun-Sep; tau Jun-Sep mean of hourly shares", "EarlyM", rho25, drho25, tau_m, pi, dpi, True)]
    L += ["## Ratios", "",
          "| Version | Benchmark tau*pi | R | Delta 95% | Fieller 95% | Permutation-inversion 95% set | p(R=1) |",
          "|---|---|---|---|---|---|---|"]
    for lab, key, a, da, tau, p_, dp_, paired in rows:
        bench, dbench = tau * p_, tau * dp_
        R = a / bench
        sa, sb = da.std(ddof=1), dbench.std(ddof=1)
        cov = np.cov(da, dbench)[0, 1] if paired else 0.0
        se_r = abs(R) * np.sqrt((sa / a) ** 2 + (sb / bench) ** 2 - 2 * cov / (a * bench))
        mask = inversion(a, da, bench, dbench, paired)
        lo, hi, unb = segment(mask, R)
        p1 = pval(a, da, bench, dbench, 1.0, paired)
        L.append(f"| {lab} | {bench:.2f} | {R:.2f} | [{R-1.96*se_r:.1f}, {R+1.96*se_r:.1f}] | {fieller(a, sa, bench, sb)} | "
                 f"{describe(mask)} | {p1:.3f} |")
        M.update({f"dr{key}": f"{R:.1f}", f"dr{key}Bench": f"{abs(bench):.1f}", f"dr{key}DLo": f"{R-1.96*se_r:.1f}",
                  f"dr{key}DHi": f"{R+1.96*se_r:.1f}", f"dr{key}PLo": f"{lo:.1f}", f"dr{key}POne": f"{p1:.3f}",
                  f"dr{key}PHi": "none" if unb else f"{hi:.1f}"})
    L += ["", "Permutation sets list every kept segment of the grid (-20 to 60; step 0.01 between -3 and 15, 0.25 outside); "
          "'inf' means the set reaches the top of the grid. As for any ratio whose denominator could be zero, unbounded "
          "sets wrap around through large negative values. p(R=1) tests b - tau*pi = 0 against the placebo draws of the "
          "same combination (all pairs when the two terms come from different periods).", ""]

    # Variance check: the hour-shift SD of the registered statistic exceeds the weekly placebo SD
    L += ["## Variance check (Fieller, normal approximation)", ""]
    cl_lo, cl_hi = macro("auCLlo", "paper/numbers_audit.tex"), macro("auCLhi", "paper/numbers_audit.tex")
    clb_lo, clb_hi = macro("auCLBlo", "paper/numbers_audit.tex"), macro("auCLBhi", "paper/numbers_audit.tex")
    # week-clustered SE implied by the reported intervals (two choices of week start); the larger is used
    sd_cl = max(cl_hi - cl_lo, clb_hi - clb_lo) / (2 * 1.96)
    first = lambda f: float(re.findall(r"\[([-\d.]+), inf\)", f)[0]) if "inf)" in f else (float(re.findall(r"\[([-\d.]+),", f)[0]) if f.startswith("[") else np.nan)
    for key, tau in [("Main", tau_w), ("MainM", tau_m)]:
        bench, sb = tau * pi, tau * dpi.std(ddof=1)
        f1, f2 = fieller(b, sd_shift, bench, sb), fieller(b, sd_cl, bench, sb)
        L.append(f"- {key}: numerator SD = hour-shift SD {sd_shift}: {f1}; numerator SD = week-clustered SE {sd_cl:.2f}: {f2}")
        M[f"dr{key}VLo"] = f"{first(f1):.1f}"
        M[f"dr{key}CLo"] = f"{first(f2):.1f}"
    M["drSdCl"] = f"{sd_cl:.1f}"
    L.append("")

    # Point ratios for the burst-free numerators (no saved placebo draws for these, so no set)
    cap, act = macro("rvPCap", "paper/numbers_review.tex"), macro("rvPAct", "paper/numbers_review.tex")
    L += ["## Burst-free numerators (point ratios only)", ""]
    for nm, val in [("Cap", cap), ("Act", act)]:
        for key, tau in [("", tau_w), ("M", tau_m)]:
            M[f"dr{nm}{key}"] = f"{val / (tau * pi):.1f}"
        L.append(f"- {nm} ({val}): R = {val / (tau_w * pi):.2f} by count, {val / (tau_m * pi):.2f} by hourly share")
    L.append("")

    # Draw sensitivity of the main by-count test of R = 1: new Jun-Sep re-datings with other seeds (all pairs)
    os.environ["AO_START"] = "2025-06-01"
    importlib.reload(F); importlib.reload(P)
    sens = []
    for sd in (11, 22, 33):
        (_,), D2 = paired_draws(w, ["fs_claude_heavy"], inc, NDRAW, np.random.default_rng(sd))
        sens.append((sd, pval(b, db, tau_w * pi, tau_w * D2[:, 0], 1.0, False)))
    L += ["Draw sensitivity, main version, p(R=1) with Jun-Sep re-datings from other seeds (all pairs): " +
          ", ".join(f"seed {sd}: {p:.3f}" for sd, p in sens), ""]
    M.update(drSensLo=f"{min(p for _, p in sens):.3f}", drSensHi=f"{max(p for _, p in sens):.3f}")

    (OUT / "results_dependence.md").write_text("\n".join(L) + "\n")
    (OUT / "tex").mkdir(exist_ok=True)
    (OUT / "tex/numbers_dependence.tex").write_text(
        "% Auto-generated by code/dependence_ratio.py (2026-12-08). Do not edit by hand.\n" +
        "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
    print("\n".join(L))


if __name__ == "__main__":
    main()
