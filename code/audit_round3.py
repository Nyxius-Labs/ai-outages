"""Rigor audit, round 3 (2026-12-07, after all results were seen; NOT part of the plan).

1. Full hour-shift distribution: the registered statistic with all treated incidents moved by k hours, for every
   k in -168..+168 with |k| > 3; plain, and with the real incidents' exposure (hours -3..+4) controlled.
   Point estimates only; compared with the registered estimate and the registered placebo band.
2. Wide event windows: exposure model and onset-dummy model with hours -24..+24, registered re-dating, permutation p.
3. Tagged share of heavy users' commits, Jun-Sep 2025: mean of hourly shares (used in the paper's benchmark) and the
   count-weighted share; benchmark tau*|pi| and the test of the 2026 estimate against it, both ways.
4. 2025 heavy users: tagged, untagged and all commits per member against non-AI developers' commits per member
   (does untagged work fall less than tagged work?), lags 0+1, registered re-dating.
Writes output/results_round3.md and output/tex/numbers_round3.tex.
"""
import os
os.environ["AO_START"], os.environ["AO_END"] = "2025-10-15", "2026-08-16"
import importlib
import pathlib
import re
import numpy as np
import pandas as pd
import statsmodels.api as sm
import analyze_full as F
import permutation as P
import audit_checks as A

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
SEED = 20261208
NDRAW = int(os.environ.get("AO_NDRAW", 1000))
M = {}


class QRModel:
    """y and regressors residualized on date and hour-of-week dummies by an exact projection (SVD basis of the dummies)."""

    def __init__(self, df, ycol):
        self.df = df.reset_index(drop=True)
        D = np.column_stack([pd.get_dummies(self.df.date).values, pd.get_dummies(self.df.how).values[:, 1:]]).astype(float)
        U, sv, _ = np.linalg.svd(D, full_matrices=False)   # D is rank deficient: keep only its column space
        self.Q = U[:, sv > sv[0] * 1e-10]
        self.y = self.R(self.df[ycol].values.astype(float))

    def R(self, X):
        return X - self.Q @ (self.Q.T @ X)

    def X(self, sub, ks, onset):
        Z = A.onset_matrix(self.df.ts, sub, ks) if onset else P.lag_matrix(self.df.ts, sub, ks)
        return self.R(Z)

    def stat(self, sub, ks, onset, picks):
        b = np.linalg.lstsq(self.X(sub, ks, onset), self.y, rcond=None)[0]
        return [b[[ks.index(k) for k in pk]].sum() for pk in picks]

    def perm(self, sub, ks, onset, picks, seed, n=NDRAW):
        rng = np.random.default_rng(seed)
        act = self.stat(sub, ks, onset, picks)
        d = np.array([self.stat(A.redate(sub, self.df.ts, rng), ks, onset, picks) for _ in range(n)])
        return act, d

    def nw(self, sub, ks, onset, pick):
        X = self.X(sub, ks, onset)
        m = sm.OLS(self.y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 24})
        r = np.zeros(X.shape[1]); r[[ks.index(k) for k in pick]] = 1
        return float(r @ m.params), float(np.sqrt(r @ m.cov_params() @ r))


def fmt(x):
    return f"{100*x:.1f}"


def main():
    L = ["# Rigor audit, round 3 checks (2026-12-07; not part of the plan)", ""]
    w = A.conf_panel()
    sub = P.treated(F.incidents())
    ts = w.ts
    qm = QRModel(w, "gap")

    # 1. Full hour-shift distribution
    real = qm.X(sub, tuple(range(-3, 5)), False)
    reg_qr = qm.stat(sub, (0, 1), False, [(0, 1)])[0]
    reg = float(pd.read_csv(OUT / "perm_draws_confirm.csv").actual.iloc[0]) / 100   # registered estimate (confirm.py)
    rows = []
    for k in [k for k in range(-168, 169) if abs(k) > 3]:
        s_ = sub.copy(); s_["start"] += pd.Timedelta(hours=k); s_["end"] += pd.Timedelta(hours=k)
        s_ = s_[(s_.start >= ts.min()) & (s_.end <= ts.max())]
        Xp = qm.X(s_, (0, 1), False)
        e1 = np.linalg.lstsq(Xp, qm.y, rcond=None)[0].sum()
        e2 = np.linalg.lstsq(np.column_stack([Xp, real]), qm.y, rcond=None)[0][:2].sum()
        rows.append((k, e1, e2))
    d = pd.DataFrame(rows, columns=["k", "plain", "ctrl"])
    d.to_csv(OUT / "hour_shifts_all.csv", index=False)
    band = (-0.069, 0.083)   # registered placebo 95% range (results_confirmation.md)
    L += ["## 1. Registered statistic with all treated incidents moved by k hours, |k| = 4..168", "",
          f"Registered estimate {100*reg:.2f} (exact FE projection here, by SVD: {100*reg_qr:.2f}); registered placebo band [{fmt(band[0])}, {fmt(band[1])}]. {len(d)} shifts.", "",
          "| Version | SD | Share outside band | Share with abs. >= registered | Rank p | Largest abs. |",
          "|---|---|---|---|---|---|"]
    for c, lab, key in [("plain", "Plain", "Plain"), ("ctrl", "Real incidents' exposure -3..+4 controlled", "Ctrl")]:
        x = d[c].values
        n_ge = int((np.abs(x) >= abs(reg)).sum())
        rp = (1 + n_ge) / (1 + len(x))
        out = float(((x < band[0]) | (x > band[1])).mean())
        L.append(f"| {lab} | {fmt(x.std(ddof=1))} | {100*out:.1f}% | {n_ge}/{len(x)} | {rp:.3f} | {fmt(np.abs(x).max())} |")
        M.update({f"rtSD{key}": fmt(x.std(ddof=1)), f"rtOut{key}": f"{100*out:.1f}", f"rtGe{key}": str(n_ge),
                  f"rtRankP{key}": f"{rp:.3f}", f"rtMax{key}": fmt(np.abs(x).max())})
    M["rtShiftN"] = str(len(d))
    big = d[np.abs(d.plain) >= abs(reg)]
    L += ["", "Shifts with |plain| >= registered: " + ", ".join(f"{k:+d} h: {fmt(e)} (controlled {fmt(c)})"
                                                          for k, e, c in big.itertuples(index=False)), ""]
    for k in (-21, -22, -23):
        r_ = d[d.k == k].iloc[0]
        M[f"rtShM{['TwOne', 'TwTwo', 'TwThree'][-21 - k]}"] = fmt(r_.plain)
        M[f"rtShM{['TwOne', 'TwTwo', 'TwThree'][-21 - k]}C"] = fmt(r_.ctrl)

    # 2. Wide event windows
    L += ["## 2. Wide event windows (hours -24..+24 in the model), registered re-dating", "",
          f"{NDRAW} draws, seed {SEED}. Hours 0..+1 summed.", "",
          "| Model | Effect | Perm. p | Placebo 95% range | 95% CI (NW 24) |", "|---|---|---|---|---|"]
    K = tuple(range(-24, 25))
    for onset, lab, key in [(False, "Exposure, hours -24..+24", "WideEx"), (True, "Onset dummies, hours -24..+24", "WideOn")]:
        a, dr = qm.perm(sub, K, onset, [(0, 1)], [SEED, int(onset)])
        a, dd = a[0], dr[:, 0]
        p = A.pval(a, dd)
        lo, hi = np.percentile(dd, [2.5, 97.5])
        e2, s2 = qm.nw(sub, K, onset, (0, 1))
        L.append(f"| {lab} | {fmt(a)} | {p:.3f} | [{fmt(lo)}, {fmt(hi)}] | [{fmt(e2-1.96*s2)}, {fmt(e2+1.96*s2)}] |")
        M.update({f"rt{key}": fmt(a), f"rt{key}P": f"{p:.3f}", f"rt{key}Lo": fmt(e2 - 1.96*s2), f"rt{key}Hi": fmt(e2 + 1.96*s2)})
    L.append("")

    # 3 and 4: 2025 sample
    os.environ["AO_START"], os.environ["AO_END"] = "2025-06-01", "2025-10-01"
    importlib.reload(F); importlib.reload(P)
    g = F.in_window(pd.read_csv(ROOT / "data/derived/group_hour_panel.csv", parse_dates=["ts"]))
    H, C = "claude_heavy", "control"
    hh = g[g.group == H]
    tau_mean = float((hh.claude_commits / hh.commits.clip(lower=1)).mean())
    tau_w = float(hh.claude_commits.sum() / hh.commits.sum())
    nums = (ROOT / "output/tex/numbers.tex").read_text()
    pi = abs(float(re.search(r"\\effFSHeavy\}\{([-\d.]+)\}", nums).group(1)))
    dconf = pd.read_csv(OUT / "perm_draws_confirm.csv")
    bp = lambda b: float(np.mean(np.abs(dconf.draw.values) >= abs(dconf.actual.iloc[0] - b)))
    b_mean, b_w = round(tau_mean, 2) * pi, tau_w * pi
    L += ["## 3. Tagged share of heavy users' commits, Jun-Sep 2025", "",
          f"Mean of hourly shares: {tau_mean:.3f}; count-weighted (all tagged / all commits): {tau_w:.3f}.",
          f"Benchmark tau x |pi| with |pi| = {pi}: {b_mean:.1f} (hourly mean, as in the paper) and {b_w:.1f} (weighted).",
          f"Test of the 2026 estimate ({dconf.actual.iloc[0]:.1f}) against minus the benchmark, registered draws: "
          f"p = {bp(-b_mean):.3f} and p = {bp(-b_w):.3f}.", ""]
    M.update(rtTauMean=f"{tau_mean:.2f}", rtTauW=f"{tau_w:.2f}", rtTauWPct=f"{100*tau_w:.0f}",
             rtBenchW=f"{b_w:.1f}", rtBenchWP=f"{bp(-b_w):.3f}")

    W = {v: g.pivot(index="ts", columns="group", values=v) for v in ["pushes", "commits", "claude_commits", "members"]}
    s = pd.DataFrame({"ts": W["pushes"].index})
    pm = lambda v, grp: (W[v][grp] / W["members"][grp]).values
    s["tag"] = np.log(pm("claude_commits", H) + 1 / W["members"][H].values) - np.log(pm("commits", C))
    s["untag"] = np.log((W["commits"][H] - W["claude_commits"][H]).values / W["members"][H].values) - np.log(pm("commits", C))
    s["all"] = np.log(pm("commits", H)) - np.log(pm("commits", C))
    _, bad = F.drop_bad_hours(F.hourly_series(keep_bad=True))
    s = s[~s.ts.isin(bad)]
    s = s[np.isfinite(s[["tag", "untag", "all"]]).all(axis=1)].reset_index(drop=True)
    s["date"] = s.ts.dt.strftime("%Y-%m-%d"); s["how"] = s.ts.dt.day_of_week * 24 + s.ts.dt.hour
    sub25 = P.treated(F.incidents())
    L += ["## 4. 2025 heavy users: commits per member against non-AI developers' commits per member (lags 0+1)", "",
          f"{len(s)} hours, {len(sub25)} incidents, {NDRAW} draws.", "",
          "| Outcome | Effect | Perm. p | Placebo 95% range | 95% CI (NW 24) |", "|---|---|---|---|---|"]
    for col, lab, key in [("tag", "Tagged commits (log, +1/members)", "Tag"), ("untag", "Untagged commits", "Untag"),
                          ("all", "All commits", "All")]:
        q = QRModel(s, col)
        a, dr = q.perm(sub25, (0, 1), False, [(0, 1)], [SEED, 25, len(key)])
        a, dd = a[0], dr[:, 0]
        p = A.pval(a, dd)
        lo, hi = np.percentile(dd, [2.5, 97.5])
        e2, s2 = q.nw(sub25, (0, 1), False, (0, 1))
        L.append(f"| {lab} | {fmt(a)} | {p:.3f} | [{fmt(lo)}, {fmt(hi)}] | [{fmt(e2-1.96*s2)}, {fmt(e2+1.96*s2)}] |")
        M.update({f"rtC{key}": fmt(a), f"rtC{key}P": f"{p:.3f}", f"rtC{key}Lo": fmt(e2 - 1.96*s2), f"rtC{key}Hi": fmt(e2 + 1.96*s2)})
    (OUT / "results_round3.md").write_text("\n".join(L) + "\n")
    (OUT / "tex/numbers_round3.tex").write_text(
        "% Auto-generated by code/audit_round3.py (rigor audit, 2026-12-07). Do not edit by hand.\n" +
        "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
    print("\n".join(L))


if __name__ == "__main__":
    main()
