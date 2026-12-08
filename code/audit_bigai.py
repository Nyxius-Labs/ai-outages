"""Checks asked for by the BIG.AI referee report of 2026-12-08 (all POST HOC; not part of docs/confirmation_plan.md).

Confirmation sample (frozen cohorts, 15 Oct 2025 - 15 Aug 2026), registered model (date + hour-of-week FE, exposure =
share of each hour an incident is open, lags of that exposure) unless stated. Effects: sums of coefficients, log points
x100. p-values: registered re-dating scheme (1,000 draws, own seeds) unless stated; intervals invert the same test
(audit_review.run / invert).

 1. Common-shock calendar: drop treated incidents whose window (3 h before start to 2 h after end) overlaps a GitHub
    status-page incident (data/status/github_incidents, any component; also Git/API/webhook components only) or one of
    four large cloud/CDN outages (data/status/cloud_major_incidents.csv); rerun the registered test and the -3..+4 model.
 2. The unmarked (comparison) group's own series, and heavy users' own series: log pushes per member on the same
    regressors (hours -24..+24 and -3..+4). If a common shock drives the dip, the comparison group's raw series dips too.
 3. Re-dating within calendar quarter instead of over the whole window (exchangeability under cohort drift).
 4. Pooled vs tercile estimates: why -11.3 lies outside -10.8 / -8.4 / -6.7.
 5. Cumulative effect, hours -6..+24, from the 49-hour model (new Figure 1, left panel).
 6. Heavy users split by the UTC block holding most of their classification-window pushes (time-zone proxy).
 7. Holm adjustment without the placebo group in the family.
Writes output/results_bigai.md, output/bigai_cum.csv, output/bigai_control_wide.csv, output/tex/numbers_bigai.tex.
"""
import os
os.environ["AO_START"], os.environ["AO_END"] = "2025-10-15", "2026-08-16"
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
import pathlib
import re
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import analyze_full as F
import permutation as P
import audit_review as R

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
SEED = 20261212
NDRAW = int(os.environ.get("AO_NDRAW", 1000))
H1 = pd.Timedelta(hours=1)
M = {}
L = []
f1, fci = R.f1, R.fci


def put(key, r):
    R.put(key, r, pfx="bg")
    M.update({k: v for k, v in R.M.items() if k.startswith("bg")})


def line(lab, n, r):
    L.append(f"| {lab} | {n} | {f1(r['e'])} | {r['p']:.3f} | {fci(r['ci'])} |")


# ---------------------------------------------------------------- 1. shock calendar
def shock_table():
    gh = F.incidents("github_incidents", drop_common=False)
    gh = gh[["name", "start", "end", "impact", "components"]].assign(src="github")
    cl = pd.read_csv(ROOT / "data/status/cloud_major_incidents.csv")
    cl = pd.DataFrame({"name": cl.name, "start": pd.to_datetime(cl.start_utc, utc=True),
                       "end": pd.to_datetime(cl.end_utc, utc=True), "impact": "major", "components": "", "src": "cloud"})
    return pd.concat([gh, cl], ignore_index=True)


def overlaps(sub, sh, before=3, after=2):
    lo, hi = sub.start - before * H1, sub.end + after * H1
    m = np.zeros(len(sub), bool)
    for a, b in zip(sh.start, sh.end):
        m |= ((lo < b) & (hi > a)).values
    return m


# ---------------------------------------------------------------- 3. re-dating within quarter
def quarter(ts):
    return ts.dt.year * 10 + (ts.dt.month - 1) // 3


def redate_q(sub, ts, rng):
    """Move each incident by a random non-zero number of weeks, keeping its start in the same calendar quarter and
    the whole incident inside the window."""
    t0, t1 = ts.min(), ts.max()
    out = sub.copy()
    q = quarter(sub.start)
    new_s, new_e = [], []
    for (st, en, qq) in zip(sub.start, sub.end, q):
        ks = np.arange(-20, 21)
        ks = ks[ks != 0]
        s2 = st + pd.to_timedelta(ks * 7, unit="D")
        e2 = en + pd.to_timedelta(ks * 7, unit="D")
        ok = (quarter(pd.Series(s2)) == qq).values & (s2 >= t0) & (e2 <= t1)
        k = rng.choice(ks[ok]) if ok.any() else 0
        new_s.append(st + pd.Timedelta(days=7 * int(k))); new_e.append(en + pd.Timedelta(days=7 * int(k)))
    out["start"], out["end"] = new_s, new_e
    return out


def _chunk_q(args):
    model, sub, Y, seed, n = args
    rng = np.random.default_rng(seed)
    return [model.coefs(redate_q(sub, model.df.ts, rng), Y) for _ in range(n)]


def run_q(model, sub, picks, seed, n=NDRAW):
    """As audit_review.run, with within-quarter re-dating."""
    cols = [model.y]
    W = [R.weights(model, pk) for pk in picks.values()]
    for w_ in W:
        ks = [model.lags[i] for i in np.flatnonzero(w_ > 0)]
        cols.append(model.R(model.raw(sub, tuple(ks)).mean(axis=1)))
    Y = np.column_stack(cols)
    act = model.coefs(sub, Y)
    sizes = [n // R.NCHUNK + (i < n % R.NCHUNK) for i in range(R.NCHUNK)]
    with ProcessPoolExecutor(R.NWORK) as ex:
        parts = list(ex.map(_chunk_q, [(model, sub, Y, [int(seed), i], s) for i, s in enumerate(sizes)]))
    draws = np.array([b for part in parts for b in part])
    res = {}
    for j, (lab, w_) in enumerate(zip(picks, W)):
        a_y, d_y = w_ @ act[:, 0], draws[:, :, 0] @ w_
        a_x, d_x = w_ @ act[:, j + 1], draws[:, :, j + 1] @ w_
        res[lab] = dict(e=a_y, p=float(np.mean(np.abs(d_y) >= abs(a_y))), ci=R.invert(a_y, d_y, a_x, d_x),
                        band=tuple(np.percentile(d_y, [2.5, 97.5])), draws=d_y)
    return res


def main():
    global L
    k = iter(range(1, 1000))
    nxt = lambda: SEED + next(k)
    w = R.conf_panel()
    inc = F.incidents()
    sub = P.treated(inc)
    EV = (-3, -2, -1, 0, 1, 2, 3, 4)
    pk = {"pre": (-3, -2, -1), "s": (0, 1)}
    std = {"s": (0, 1)}
    L.extend(["# BIG.AI referee checks (2026-12-08; all post hoc, not part of the registered plan)", "",
              f"Registered model and re-dating unless stated; {NDRAW} draws per row, seeds {SEED}+k; intervals invert the "
              "same test. Effects are sums of coefficients, log points x100.", ""])

    # 1. shocks
    sh = shock_table()
    sh_w = sh[(sh.end > w.ts.min() - 24 * H1) & (sh.start < w.ts.max() + 24 * H1)]
    ghw = sh_w[sh_w.src == "github"]
    # GitHub incidents about Copilot or the AI models it serves (several name Claude models): these can be downstream of
    # the same Anthropic failure, so they are not independent common shocks
    ai = ghw.components.str.contains("Copilot") | ghw.name.str.contains(
        r"Copilot|Claude|Haiku|Opus|Sonnet|Fable|GPT|model|CCA|CCR", case=False, regex=True)
    gh_push = ghw[ghw.components.str.contains("|".join(F.GITHUB_PUSH_COMPONENTS), regex=True)]
    sets = {"GhAll": ghw, "GhNonAi": ghw[~ai], "GhPush": gh_push, "Cloud": sh_w[sh_w.src == "cloud"],
            "Any": pd.concat([ghw[~ai], sh_w[sh_w.src == "cloud"]])}
    labs = {"GhAll": "any GitHub status incident", "GhNonAi": "GitHub incident not about Copilot or AI models",
            "GhPush": "GitHub incident touching Git operations, API or webhooks",
            "Cloud": "one of four large cloud/CDN outages", "Any": "non-AI GitHub or cloud incident"}
    M["bgGhAiN"] = str(int((ai & (ghw.start >= w.ts.min())).sum()))
    rngb = np.random.default_rng(SEED + 777)
    m01b = R.XModel(w, "gap", (0, 1))
    pt01 = lambda s_: 100 * float(m01b.coefs(s_, m01b.y[:, None])[:, 0].sum())
    L += ["## 1. Common shocks: drop treated incidents overlapping GitHub or cloud incidents", "",
          f"GitHub status incidents in the window: {int((sets['GhAll'].start >= pd.Timestamp('2025-10-15', tz='UTC')).sum())} "
          f"(of which {len(gh_push)} touch Git operations, API or webhooks, incl. a day either side). Cloud/CDN list: "
          + "; ".join(f"{r.name} {r.start:%Y-%m-%d %H:%M}-{r.end:%H:%M} UTC" for r in sets["Cloud"].itertuples()) + ".",
          "Overlap: treated incident from 3 h before its start to 2 h after its end intersects the shock.", "",
          "| Drop treated incidents overlapping | Kept | Hours -3..-1 | p | 95% CI | Hours 0..+1 (-3..+4 model) | p | 95% CI | Registered 0..+1 | p | 95% CI |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    BEN = []
    M["bgGhN"] = str(int((sets["GhAll"].start >= pd.Timestamp("2025-10-15", tz="UTC")).sum()))
    for key, s_ in sets.items():
        m = overlaps(sub, s_)
        keep = sub[~m]
        r = R.run(R.XModel(w, "gap", EV), keep, pk, nxt())
        r2 = R.run(R.XModel(w, "gap", (0, 1)), keep, std, nxt())["s"]
        put(f"Sh{key}Pre", r["pre"]); put(f"Sh{key}Main", r["s"]); put(f"Sh{key}Reg", r2)
        M[f"bgSh{key}Drop"] = str(int(m.sum())); M[f"bgSh{key}Keep"] = str(len(keep))
        # benchmark: drop as many randomly chosen treated incidents (200 draws)
        rb = np.array([pt01(sub.iloc[np.sort(rngb.choice(len(sub), len(keep), replace=False))]) for _ in range(200)])
        M[f"bgSh{key}RandMean"] = f"{rb.mean():.1f}"; M[f"bgSh{key}RandSD"] = f"{rb.std():.1f}"
        M[f"bgSh{key}RandShare"] = f"{100*np.mean(rb >= 100*r2['e']):.0f}"
        BEN.append(f"- {labs[key]}: dropping {int(m.sum())} random treated incidents instead gives mean {rb.mean():+.1f} "
                   f"(sd {rb.std():.1f}); {100*np.mean(rb >= 100*r2['e']):.0f}% of random drops give an estimate at least as "
                   f"close to zero as {100*r2['e']:+.1f}.")
        L.append(f"| {labs[key]} | {len(keep)} (drop {int(m.sum())}) | {f1(r['pre']['e'])} | {r['pre']['p']:.3f} | "
                 f"{fci(r['pre']['ci'])} | {f1(r['s']['e'])} | {r['s']['p']:.3f} | {fci(r['s']['ci'])} | {f1(r2['e'])} | "
                 f"{r2['p']:.3f} | {fci(r2['ci'])} |")
    L += ["", "Random-drop benchmark (registered model, point estimates):"] + BEN + [""]

    # 2. raw series of each group
    w["lc"] = np.log(w.ppm_control); w["lh"] = np.log(w.ppm_heavy)
    KS = tuple(range(-24, 25))
    L += ["## 2. Each group's own series (log pushes per member, same regressors; not differenced)", "",
          "| Series | Model | Hours -3..-1 | p | 95% CI | Hours 0..+1 | p | 95% CI |", "|---|---|---|---|---|---|---|---|"]
    for key, col, lab in [("Ctl", "lc", "Unmarked developers"), ("Hv", "lh", "Heavy users")]:
        r = R.run(R.XModel(w, col, EV), sub, pk, nxt())
        put(f"Raw{key}Pre", r["pre"]); put(f"Raw{key}Main", r["s"])
        L.append(f"| {lab} | exposure -3..+4 | {f1(r['pre']['e'])} | {r['pre']['p']:.3f} | {fci(r['pre']['ci'])} | "
                 f"{f1(r['s']['e'])} | {r['s']['p']:.3f} | {fci(r['s']['ci'])} |")
        picks = {f"k{x}": (x,) for x in KS}
        picks.update({"pre3": (-3, -2, -1), "s": (0, 1)})
        rw = R.run(R.XModel(w, col, KS), sub, picks, nxt())
        put(f"RawW{key}Pre", rw["pre3"]); put(f"RawW{key}Main", rw["s"])
        L.append(f"| {lab} | hours -24..+24 | {f1(rw['pre3']['e'])} | {rw['pre3']['p']:.3f} | {fci(rw['pre3']['ci'])} | "
                 f"{f1(rw['s']['e'])} | {rw['s']['p']:.3f} | {fci(rw['s']['ci'])} |")
        if key == "Ctl":
            out_n = sum(not (rw[f"k{x}"]["band"][0] <= rw[f"k{x}"]["e"] <= rw[f"k{x}"]["band"][1]) for x in KS)
            M["bgRawCtlOut"] = str(out_n)
            pd.DataFrame({"rel_hour": KS, "effect_pct": [100 * rw[f"k{x}"]["e"] for x in KS],
                          "placebo_lo_pct": [100 * rw[f"k{x}"]["band"][0] for x in KS],
                          "placebo_hi_pct": [100 * rw[f"k{x}"]["band"][1] for x in KS]}).round(3) \
                .to_csv(OUT / "bigai_control_wide.csv", index=False)
    L += ["", f"Unmarked developers, hours -24..+24: {M['bgRawCtlOut']} of 49 coefficients outside their placebo 2.5-97.5 "
          "range (output/bigai_control_wide.csv).", ""]

    # 3. within-quarter re-dating
    L += ["## 3. Re-dating within calendar quarter (each incident moved by whole weeks, start kept in its quarter)", "",
          "| Row | Incidents | Effect | p | 95% CI |", "|---|---|---|---|---|"]
    r = run_q(R.XModel(w, "gap", (0, 1)), sub, std, nxt())["s"]
    put("QReg", r); line("Registered test (heavy, 0..+1)", len(sub), r)
    r = run_q(R.XModel(w, "gap", EV), sub, pk, nxt())
    put("QPre", r["pre"]); line("Hours -3..-1 (exposure -3..+4)", len(sub), r["pre"])
    far = [x for x in KS if abs(x) >= 4]
    rq = run_q(R.XModel(w, "gap", KS), sub, {"s": (0, 1), "cwin": {0: 1.0, 1: 1.0, **{x: -2.0 / len(far) for x in far}}}, nxt())
    put("QWMain", rq["s"]); line("Hours 0..+1, 49-hour model (clean baseline)", len(sub), rq["s"])
    put("QWCWin", rq["cwin"]); line("Hours 0..+1 minus rest of window", len(sub), rq["cwin"])
    L.append("")

    # 4. pooled vs terciles
    cl, pu = R.actor_data()
    hv = cl[cl.group == "claude_heavy"].set_index("actor")
    q1, q2 = np.percentile(hv.tagged, [100 / 3, 200 / 3])
    tiers = {"A": hv.tagged <= q1, "B": (hv.tagged > q1) & (hv.tagged <= q2), "C": hv.tagged > q2}
    ppm = {}
    for nm, mem in tiers.items():
        keep = set(hv.index[mem.values])
        s = pu[pu.actor.isin(keep)].groupby("ts").pushes.sum().reindex(w.ts).fillna(0).values
        ppm[nm] = (s, len(keep))
    tot = sum(s for s, _ in ppm.values())
    shares = {nm: s.sum() / tot.sum() for nm, (s, _) in ppm.items()}
    d4 = w.copy()
    for nm, (s, n) in ppm.items():
        d4[f"g{nm}"] = np.log(np.where(s > 0, s / n, np.nan)) - np.log(d4.ppm_control)
        d4[f"sh{nm}"] = s / np.maximum(tot, 1)
    d4 = d4[np.isfinite(d4[["gA", "gB", "gC"]]).all(axis=1)].reset_index(drop=True)
    # linearised pooled outcome with fixed (window-average) push shares, and with each hour's own shares
    d4["lin_fixed"] = sum(shares[nm] * d4[f"g{nm}"] for nm in "ABC")
    d4["lin_hour"] = sum(d4[f"sh{nm}"] * d4[f"g{nm}"] for nm in "ABC")
    m4 = R.XModel(d4, "gap", (0, 1))
    pt = lambda col: 100 * float(R.XModel(d4, col, (0, 1)).coefs(sub, R.XModel(d4, col, (0, 1)).y[:, None])[:, 0].sum())
    vals = {c: pt(c) for c in ["gap", "gA", "gB", "gC", "lin_fixed", "lin_hour"]}
    # incident-hour push shares of the top tercile vs its average share
    D0 = m4.raw(sub, (0,))[:, 0] > 0
    shC_inc = float((d4.shC[D0]).mean()); shC_all = float(d4.shC.mean())
    M.update(bgTerA=f"{vals['gA']:.1f}", bgTerB=f"{vals['gB']:.1f}", bgTerC=f"{vals['gC']:.1f}", bgTerPool=f"{vals['gap']:.1f}",
             bgTerLinFix=f"{vals['lin_fixed']:.1f}", bgTerLinHour=f"{vals['lin_hour']:.1f}",
             bgShA=f"{100*shares['A']:.0f}", bgShB=f"{100*shares['B']:.0f}", bgShC=f"{100*shares['C']:.0f}",
             bgShCInc=f"{100*shC_inc:.0f}", bgShCAll=f"{100*shC_all:.0f}")
    L += ["## 4. Pooled estimate vs tercile estimates (point estimates on the same hours)", "",
          f"Hours with pushes in every tercile: {len(d4)} of {len(w)}. Push shares over the window: lowest {100*shares['A']:.0f}%, "
          f"middle {100*shares['B']:.0f}%, top {100*shares['C']:.0f}%. Top tercile's mean hourly push share: {100*shC_all:.0f}% "
          f"over all hours, {100*shC_inc:.0f}% in exposed hours.", "",
          "| Outcome (hours 0..+1, registered model) | Effect |", "|---|---|",
          f"| Pooled heavy group (registered outcome) | {vals['gap']:+.1f} |",
          f"| Lowest / middle / top tercile | {vals['gA']:+.1f} / {vals['gB']:+.1f} / {vals['gC']:+.1f} |",
          f"| Share-weighted average of tercile gaps, window-average shares | {vals['lin_fixed']:+.1f} |",
          f"| Share-weighted average of tercile gaps, each hour's own shares | {vals['lin_hour']:+.1f} |", "",
          "The log of a group mean is not the average of subgroup logs: log(sum_i n_i y_i) moves with each hour's push shares, "
          "which swing with bursty accounts. The difference between the pooled estimate and the share-weighted averages is "
          "the Jensen / composition term; a developer-level panel is deferred.", ""]

    # 5. cumulative effect -6..+24 (49-hour model)
    picks = {f"c{x}": tuple(range(-6, x + 1)) for x in range(-6, 25)}
    rc = R.run(R.XModel(w, "gap", KS), sub, picks, nxt())
    cum = pd.DataFrame({"rel_hour": list(range(-6, 25)),
                        "cum_pct": [100 * rc[f"c{x}"]["e"] for x in range(-6, 25)],
                        "lo_pct": [100 * rc[f"c{x}"]["band"][0] for x in range(-6, 25)],
                        "hi_pct": [100 * rc[f"c{x}"]["band"][1] for x in range(-6, 25)]}).round(3)
    cum.to_csv(OUT / "bigai_cum.csv", index=False)
    for x, nm in ((-1, "CumPre"), (1, "CumOne"), (24, "CumDay")):
        put(nm, rc[f"c{x}"])
    L += ["## 5. Cumulative effect from hour -6 (49-hour model; output/bigai_cum.csv)", "",
          "| Through hour | Cumulative effect | p | 95% CI |", "|---|---|---|---|"]
    for x in (-1, 0, 1, 3, 6, 12, 24):
        L.append(f"| {x:+d} | {f1(rc[f'c{x}']['e'])} | {rc[f'c{x}']['p']:.3f} | {fci(rc[f'c{x}']['ci'])} |")
    L.append("")

    # 6. time-zone proxy
    HOD = hv[[f"h{i:02d}" for i in range(24)]].values
    blocks = np.stack([HOD[:, 0:8].sum(1), HOD[:, 8:16].sum(1), HOD[:, 16:24].sum(1)], 1)
    blk = pd.Series(blocks.argmax(1), index=hv.index)
    L += ["## 6. Heavy users by the UTC block with most classification-window pushes (time-zone proxy)", "",
          "| Block | Accounts | Effect | p | 95% CI |", "|---|---|---|---|---|"]
    for b, nm in enumerate(["00-08", "08-16", "16-24"]):
        n, _ = R.subgroup_gap(w, pu, blk == b, f"gap_tz{b}")
        d_ = w[np.isfinite(w[f"gap_tz{b}"])].reset_index(drop=True)
        r = R.run(R.XModel(d_, f"gap_tz{b}", (0, 1)), sub, std, nxt())["s"]
        put(f"Tz{'ABC'[b]}", r); M[f"bgTz{'ABC'[b]}N"] = f"{n:,}"
        L.append(f"| {nm} UTC | {n} | {f1(r['e'])} | {r['p']:.3f} | {fci(r['ci'])} |")
    tod = (sub.start.dt.hour // 8).value_counts(normalize=True).reindex(range(3)).fillna(0)
    M.update(bgIncA=f"{100*tod[0]:.0f}", bgIncB=f"{100*tod[1]:.0f}", bgIncC=f"{100*tod[2]:.0f}")
    L += ["", f"Treated incidents starting in each block: {100*tod[0]:.0f}% / {100*tod[1]:.0f}% / {100*tod[2]:.0f}%.", ""]

    # 7. Holm without the placebo group
    reg = (OUT / "results_confirmation.md").read_text()
    pa = float(re.search(r"All Claude users' pushes vs controls \| [^|]+\| [^|]+\| ([\d.]+)", reg).group(1))
    pl = float(re.search(r"Light Claude users' pushes vs controls \| [^|]+\| [^|]+\| ([\d.]+)", reg).group(1))
    h = R.holm(np.array([pa, pl]))
    M.update(bgHolmAll=f"{h[0]:.3f}", bgHolmLight=f"{h[1]:.3f}")
    L += ["## 7. Holm adjustment over the two Claude-user groups only (placebo group left out)", "",
          f"Registered p: all users {pa:.3f}, light users {pl:.3f}; Holm over two: {h[0]:.3f}, {h[1]:.3f}.", ""]

    (OUT / "results_bigai.md").write_text("\n".join(L) + "\n")
    (OUT / "tex/numbers_bigai.tex").write_text(
        "% Auto-generated by code/audit_bigai.py (BIG.AI referee checks, 2026-12-08; post hoc). Do not edit by hand.\n" +
        "".join(f"\\newcommand{{\\{k_}}}{{{v}}}\n" for k_, v in M.items() if re.fullmatch(r"[A-Za-z]+", k_)))
    print("\n".join(L))


if __name__ == "__main__":
    main()
