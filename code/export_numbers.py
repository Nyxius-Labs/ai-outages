"""Write output/tex/numbers.tex (+ tab_*.tex): LaTeX macros and tables for every number quoted in the text, read from output/.

Keeps the paper in sync with the code. Run after `make results`.
"""
import pathlib
import re
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
TEXOUT = OUT / "tex"  # LaTeX numbers/tables for the paper (copy into the paper-draft branch)
TEXOUT.mkdir(exist_ok=True)
macros = {}


def perm_row(label_start, fname="results_permutation.md"):
    for line in (OUT / fname).read_text().splitlines():
        if line.startswith("| " + label_start):
            cells = [c.strip() for c in line.strip("|").split("|")]
            eff = float(cells[1].rstrip("%"))
            lo, hi = [float(x) for x in re.findall(r"[-+]?\d+\.\d+", cells[2])]
            return eff, lo, hi, float(cells[3])
    raise KeyError(label_start)


ROWS = [("Agg", "log Claude-trailer commits (aggregate)"),
        ("Other", "log other-AI commits"),
        ("FS", "Claude users: tagged commits per member"),
        ("Gap", "Claude users' pushes vs non-AI devs"),
        ("FSHeavy", "Heavy Claude users: tagged commits per member"),
        ("GapHeavy", "Heavy Claude users' pushes vs non-AI devs"),
        ("FSLight", "Light Claude users: tagged commits per member"),
        ("GapLight", "Light Claude users' pushes vs non-AI devs"),
        ("GapOther", "Other-AI users' pushes"),
        ("WAgg", "WLS: log Claude-trailer commits"),
        ("WFS", "WLS: Claude users: tagged"),
        ("WGap", "WLS: Claude users' pushes"),
        ("WFSHeavy", "WLS: Heavy Claude users: tagged"),
        ("WGapHeavy", "WLS: Heavy Claude users' pushes"),
        ("AggAll", "Robustness: log Claude-trailer commits, incl."),
        ("GapAll", "Robustness: Claude users' gap, incl.")]
for suffix, fname in [("", "results_permutation.md"), ("Ext", "results_permutation_ext.md")]:
    if not (OUT / fname).exists():
        continue
    for key, lab in ROWS:
        try:
            e, lo, hi, p = perm_row(lab, fname)
        except KeyError:
            continue
        k = key + suffix
        macros[f"eff{k}"] = f"{e:.1f}"; macros[f"lo{k}"] = f"{lo:.1f}"
        macros[f"hi{k}"] = f"{hi:.1f}"; macros[f"p{k}"] = f"{p:.3f}"
    for line in (OUT / fname).read_text().splitlines():
        m_ = re.match(r"- (Claude users|Heavy Claude users|Light Claude users): .*ρ/π = ([-\d.]+); .*τ = ([\d.]+); unreplaced share \(ρ/π\)/τ = ([-\d.]+)", line)
        if m_:
            g_ = {"Claude users": "", "Heavy Claude users": "Heavy", "Light Claude users": "Light"}[m_.group(1)]
            macros[f"elas{g_}{suffix}"], macros[f"tagShare{g_}{suffix}"], macros[f"unrep{g_}{suffix}"] = m_.group(2), m_.group(3), m_.group(4)
    # Drop in total pushes if only the tagged work were lost (no replacement, nothing else stalls): tau * |pi|
    if f"tagShareHeavy{suffix}" in macros and f"effFSHeavy{suffix}" in macros:
        macros[f"onlyTaggedHeavy{suffix}"] = f"{float(macros[f'tagShareHeavy{suffix}']) * abs(float(macros[f'effFSHeavy{suffix}'])):.1f}"

# ---- Table: developer groups, both samples ----
def cellp(lab, fname):
    try:
        e, lo, hi, p = perm_row(lab, fname)
        return f"${e:+.1f}$ & {p:.3f}"
    except (KeyError, FileNotFoundError):
        return "& "
G = [("All Claude users", "Claude users: tagged commits per member", "Claude users' pushes vs non-AI devs",
      "WLS: Claude users: tagged", "WLS: Claude users' pushes"),
     ("Heavy users ($\\geq$10 tagged/week)", "Heavy Claude users: tagged commits per member", "Heavy Claude users' pushes vs non-AI devs",
      "WLS: Heavy Claude users: tagged", "WLS: Heavy Claude users' pushes"),
     ("Light users (1--9 tagged/week)", "Light Claude users: tagged commits per member", "Light Claude users' pushes vs non-AI devs", None, None)]
body = []
for name, fs_, rf_, wfs, wrf in G:
    for kind, l1, lw in [("Tagged commits per member ($\\pi$)", fs_, wfs), ("Pushes, relative to unmarked ($\\rho$)", rf_, wrf)]:
        body.append(f"{name if kind.startswith('Tagged') else ''} & {kind} & {cellp(l1, 'results_permutation.md')} & "
                    f"{cellp(l1, 'results_permutation_ext.md')} & {cellp(lw, 'results_permutation_ext.md') if lw else '& '} \\\\")
body.append(f"Other-AI users (placebo) & Pushes, relative to unmarked & {cellp('Other-AI users', 'results_permutation.md')} & "
            f"{cellp('Other-AI users', 'results_permutation_ext.md')} & & \\\\")
tab_g = r"""\begin{table}[t]\centering\small
\caption{Developer output during incidents}\label{tab:groups}
\resizebox{\linewidth}{!}{\begin{tabular}{llrrrrrr}\toprule
 & & \multicolumn{2}{c}{Jun--Sep, OLS} & \multicolumn{2}{c}{Feb--Sep, OLS} & \multicolumn{2}{c}{Feb--Sep, WLS}\\
Group & Outcome & effect & $p$ & effect & $p$ & effect & $p$\\\midrule
""" + "\n".join(body) + r"""
\bottomrule\end{tabular}}
\begin{minipage}{.97\linewidth}\footnotesize\vspace{3pt}
Notes: Effects are the sum of coefficients at lags 0 and 1 on pooled exposure to major/critical incidents touching the API or Claude Code, in log points; permutation $p$-values from 1{,}000 re-datings. Groups are formed from each developer's previous 168 hours. $\pi$: $\log$ of (Claude-tagged commits $+1$) per group member. $\rho$: $\log$ pushes per member of the group minus the same for developers with no AI marker in their commits (unmarked developers), same hour. Date and hour-of-week fixed effects. WLS weights hours by lagged group size. The extended sample starts at Claude Code's research preview (24 February 2025), when groups were small.
\end{minipage}\end{table}
"""
(TEXOUT / "tab_groups.tex").write_text(tab_g)

ev = pd.read_csv(OUT / "pooled_event_study.csv").set_index("rel_hour")
macros["evZero"] = f"{ev.loc[0, 'effect_pct']:.1f}"
macros["evZeroLo"] = f"{ev.loc[0, 'placebo_lo_pct']:.1f}"
macros["evZeroHi"] = f"{ev.loc[0, 'placebo_hi_pct']:.1f}"
macros["evPostMaxAbs"] = f"{ev.loc[1:4, 'effect_pct'].abs().max():.1f}"

inc = pd.read_csv(OUT / "incidents_used.csv")
pooled = inc[inc.code_scope & inc.impact.isin(["critical", "major"])]
macros["nIncidents"] = str(len(inc)); macros["nPooled"] = str(len(pooled))
macros["medDur"] = f"{pooled.hours.median():.2f}"

import sys
sys.path.insert(0, str(ROOT / "code"))
import analyze_full as F
s = F.hourly_series()
macros["nHours"] = f"{len(s):,}"
macros["sharePct"] = f"{100 * s.claude.sum() / s.listed.sum():.2f}"
from groups_io import load_wide
m = load_wide(ROOT / "data/derived/group_hour_panel.csv")
macros["claudeUsersMean"] = f"{m.members_claude_user.mean():,.0f}"
macros["claudeUsersMin"] = f"{m.members_claude_user.min():,.0f}"
macros["claudeUsersMax"] = f"{m.members_claude_user.max():,.0f}"
macros["controlsMean"] = f"{m.members_control.mean()/1e6:.2f}"
if "members_claude_heavy" in m:
    macros["heavyMean"] = f"{m.members_claude_heavy.mean():,.0f}"
import os
os.environ["AO_START"] = "2025-02-24"
import importlib
F2 = importlib.reload(F)
se = F2.hourly_series()
macros["nHoursExt"] = f"{len(se):,}"
macros["nPooledExt"] = str(int((F2.incidents().pipe(lambda i: i[i.code_scope & i.impact.isin(["critical", "major"])])).shape[0]))
os.environ["AO_START"] = "2025-06-01"
importlib.reload(F)

tex = "% Auto-generated by code/export_numbers.py. Do not edit by hand.\n" + "".join(
    f"\\newcommand{{\\{k}}}{{{v.replace(',', '{,}')}}}\n" for k, v in macros.items())
(TEXOUT / "numbers.tex").write_text(tex)
print(tex)


# ---- Table: severity x scope (from output/results_full.md, Claude-trailer section) ----
def md_section(path, header):
    rows, on = [], False
    for line in pathlib.Path(path).read_text().splitlines():
        if line.startswith("## "):
            on = line.strip() == header
            continue
        if on and line.startswith("| ") and not line.startswith("| Treatment"):
            rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows


LAB = {"critical_code": "Critical, API/Claude Code", "major_code": "Major, API/Claude Code",
       "minor_code": "Minor, API/Claude Code", "critical_app": "Critical, claude.ai only",
       "major_app": "Major, claude.ai only", "minor_app": "Minor, claude.ai only", "copilot": "GitHub Copilot incident"}
def cell(c):
    c = c.replace("**", "")
    m_ = re.match(r"([-+]?\d+\.\d+) \(([\d.]+|nan)\)", c)
    return f"${m_.group(1)}$ & ({m_.group(2)})" if m_ else "& "
body = []
for r in md_section(OUT / "results_full.md", "## Claude-trailer commits"):
    name, hrs = re.match(r"(\w+) \((\d+) h exposed\)", r[0]).groups()
    body.append(f"{LAB.get(name, name)} & {hrs} & {cell(r[2])} & {cell(r[3])} & {cell(r[4])} \\\\")
    m_ = re.match(r"([-+]?\d+\.\d+)", r[3].replace("**", ""))
    if name in ("critical_code", "major_code", "minor_code") and m_:     # incident-hour coefficient, for the text
        macros[{"critical_code": "sevCrit", "major_code": "sevMajor", "minor_code": "sevMinor"}[name]] = m_.group(1)
tab = r"""\begin{table}[t]\centering\small
\caption{Claude-tagged commits by type of incident}\label{tab:severity}
\begin{tabular}{lr rr rr rr}\toprule
 & Hours & \multicolumn{2}{c}{1 h before} & \multicolumn{2}{c}{Incident hour} & \multicolumn{2}{c}{1 h after}\\
Incident type & exposed & coef. & (SE) & coef. & (SE) & coef. & (SE)\\\midrule
""" + "\n".join(body) + r"""
\bottomrule\end{tabular}
\begin{minipage}{.95\linewidth}\footnotesize\vspace{3pt}
Notes: Hourly regression of $\log(1+\text{Claude-tagged commits})$ on incident exposure (share of the hour covered), by severity $\times$ scope, with two leads and three lags of each, $\log(1+\text{listed commits})$, date and hour-of-week fixed effects. Coefficients $\times 100$ (log points). Newey--West standard errors (24 lags) in parentheses. With few exposed hours these are only a guide; Table~\ref{tab:robust} gives permutation $p$-values. Excludes the 12 June 2025 Google Cloud outage.
\end{minipage}\end{table}
"""
(TEXOUT / "tab_severity.tex").write_text(tab)


# ---- Table: robustness (from output/results_robustness{TAG}.md) ----
rob = OUT / "results_robustness.md"
if rob.exists():
    rows = []
    sec = None
    for line in rob.read_text().splitlines():
        if line.startswith("## "):
            sec = line
        if line.startswith("| ") and not line.startswith("| Specification") and not line.startswith("| Test") \
                and not line.startswith("|---"):
            c = [x.strip() for x in line.strip("|").split("|")]
            if sec is None:
                rows.append((c[0], f"${c[1].replace('%', '')}$ & $[{c[2].strip('[]')}]$ & {c[3]} \\\\"))
            else:
                jl = c
        if line.startswith("Range of estimates:"):
            lo_, hi_ = re.findall(r"[-+]?\d+\.\d+", line)
            macros["looLo"], macros["looHi"] = lo_, hi_
    macros["pLeadsJoint"] = jl[3]
    # selected rows of the alternative-specifications table, for the text
    for lab_, rest in rows:
        e_, p_ = re.match(r"\$([-+]?[\d.]+)\$ & .* & ([\d.]+)", rest).groups()
        for start, key in [("Drop 25 Jul", "robJul"), ("Leads -2,-1", "robLeads"), ("Drop ", "robGH")]:
            if lab_.startswith(start) and f"eff{key}" not in macros and not (key == "robGH" and "Jul" in lab_):
                macros[f"eff{key}"], macros[f"p{key}"] = e_, p_
                if key == "robGH":
                    macros["ghHours"] = re.match(r"Drop (\d+)", lab_).group(1)
    RLAB = {"Main (lags 0+1)": r"\textbf{Main estimate (incident hour and next)}", "Lag 0 only": "Incident hour only",
            "Lags 0-3 summed (incl. catch-up)": "Incident hour and next three",
            "Leads -2,-1 summed, lags in model": "Two hours before (should be zero)",
            "Lags 0+1, with leads -2..-1 and lags 2..3 in model": "Main, with earlier and later hours in model",
            "Drop 25 Jul 2025 cluster (4 incidents)": "Drop 25 July 2025 (4 incidents)",
            "US working hours (13-23 UTC, Mon-Fri)": "US working hours",
            "Critical only": "Critical incidents", "Major only": "Major incidents", "Minor (API/Claude Code)": "Minor incidents",
            "Placebo: major/critical claude.ai-only incidents": "claude.ai-only incidents (placebo)",
            "Cross-placebo: GitHub Copilot incidents": "GitHub Copilot incidents (placebo)"}
    PANELS = [("A. Timing", ["Main (lags 0+1)", "Lag 0 only", "Lags 0-3", "Leads -2,-1", "Lags 0+1, with leads"]),
              ("B. Sample", ["Drop 25 Jul", "Weekdays only", "US working hours", "Other hours", "Drop "]),
              ("C. Which incidents", ["Critical only", "Major only", "Minor", "Placebo:", "Cross-placebo"])]
    lines_, used = [], set()
    for title, keys in PANELS:
        lines_.append(r"\multicolumn{4}{l}{\emph{" + title + r"}}\\")
        for k_ in keys:
            for lab_, rest in rows:
                if lab_.startswith(k_) and lab_ not in used:
                    used.add(lab_)
                    nice = RLAB.get(lab_) or re.sub(r"Drop (\d+) hours with GitHub incidents.*", r"Drop \1 hours with GitHub incidents", lab_)
                    lines_.append(f"\\quad {nice} & {rest}")
                    break
    assert len(used) == len(rows), [r_[0] for r_ in rows if r_[0] not in used]
    tex_r = r"""\begin{table}[t]\centering\small
\caption{Claude-tagged commits: alternative specifications}\label{tab:robust}
\begin{tabular}{lrcr}\toprule
Specification & Effect & Placebo 95\% range & Perm.\ $p$\\\midrule
""" + "\n".join(lines_) + r"""
\bottomrule\end{tabular}
\begin{minipage}{.95\linewidth}\footnotesize\vspace{3pt}
Notes: Outcome $\log(1+\text{Claude-tagged commits})$, hourly, June--September 2025. Unless stated, the treatment is major or critical incidents touching the API or Claude Code, and the effect is the sum of the incident-hour and next-hour coefficients $\times100$. Each row re-dates its own incidents 500 times; the range and $p$-value come from those re-datings, so the main row differs slightly from the text, which uses 1{,}000. US working hours are 13--23 UTC on weekdays.
\end{minipage}\end{table}
"""
    (TEXOUT / "tab_robust.tex").write_text(tex_r.replace("&", "&").replace("%", r"\%").replace(r"\\%", r"\%"))
    tex = "% Auto-generated by code/export_numbers.py. Do not edit by hand.\n" + "".join(
        f"\\newcommand{{\\{k}}}{{{v.replace(',', '{,}')}}}\n" for k, v in macros.items())
    (TEXOUT / "numbers.tex").write_text(tex)


# ---- Back-of-envelope: tagged commits lost to incidents (main sample) ----
import permutation as P
inc_m = F.incidents()
D = P.lag_matrix(s.ts, P.treated(inc_m), (0,))[:, 0]
eff_frac = 1 - np.exp(float(macros["effAgg"]) / 100)          # summed lag-0+1 effect as a share
exp_hours = D.sum()                                              # incident-hour equivalents
lost_per_hour = eff_frac * s.claude.mean()
macros["expHours"] = f"{exp_hours:.0f}"
macros["meanTagged"] = f"{s.claude.mean():.0f}"
macros["lostPerHour"] = f"{lost_per_hour:.0f}"
macros["lostTotal"] = f"{(eff_frac * (D * s.claude.values).sum()):,.0f}"
macros["lostShareTotal"] = f"{100 * eff_frac * (D * s.claude.values).sum() / s.claude.sum():.2f}"

# ---- Confirmation sample (output/results_confirmation.md), if run ----
cf = OUT / "results_confirmation.md"
if cf.exists():
    txt = cf.read_text()
    def crow(prefix, holm_col=False):
        for line in txt.splitlines():
            if line.startswith("| " + prefix):
                c = [x.strip() for x in line.strip("|").split("|")]
                lo_, hi_ = re.findall(r"[-+]?\d+\.\d+", c[2])
                return c[1].rstrip("%"), lo_, hi_, c[3], (c[4] if holm_col and len(c) > 4 else None)
        raise KeyError(prefix)
    for key, pre, hc in [("CHeavy", "Heavy Claude users' pushes vs controls", False),
                         ("CAll", "All Claude users' pushes", True), ("CLight", "Light Claude users' pushes", True),
                         ("COther", "Other-AI users' pushes", True), ("CCatch", "Lags 0-3 summed", False),
                         ("CCrit", "Critical only", False), ("CMajor", "Major only", False),
                         ("CApp", "Placebo treatment", False), ("CCop", "Cross-placebo", False),
                         ("CGH", "Drop ", False), ("CLagZero", "Lag 0 only", False),
                         ("CLeadsIn", "Lags 0+1, with leads", False), ("CTotal", "Total, hours", False),
                         ("CPost", "Hours +2..+4", False)]:
        try:
            e_, lo_, hi_, p_, h_ = crow(pre, hc)
        except KeyError:
            continue
        macros[f"eff{key}"], macros[f"lo{key}"], macros[f"hi{key}"], macros[f"p{key}"] = e_.lstrip("+"), lo_, hi_, p_
        if h_:
            macros[f"holm{key}"] = h_
    m_ = re.search(r"\*\*Verdict: ([A-Z ]+)\*\*", txt); macros["cVerdict"] = m_.group(1).title() if m_ else "?"
    m_ = re.search(r"Outcome window \S+ to \S+: (\d+) hours used", txt); macros["cHours"] = f"{int(m_.group(1)):,}"
    m_ = re.search(r"Treatment: (\d+) major/critical", txt); macros["cIncidents"] = m_.group(1)
    for k_, lab in [("cHeavyN", "claude_heavy"), ("cLightN", "claude_light"), ("cOtherN", "other_ai"), ("cControlN", "control")]:
        m_ = re.search(lab + r" ([\d,]*\d)", txt); macros[k_] = m_.group(1) if m_ else "?"
    if "?" not in (macros["cHeavyN"], macros["cLightN"]):
        macros["cLightPerHeavy"] = str(round(int(macros["cLightN"].replace(",", "")) / int(macros["cHeavyN"].replace(",", ""))))
    def trow(lab, key, holm_=False):
        if f"eff{key}" not in macros:
            return ""
        hcol = f" & {macros.get('holm' + key, '')}" if holm_ else " & "
        return (f"{lab} & ${float(macros['eff' + key]):+.1f}$ & $[{macros['lo' + key]}, {macros['hi' + key]}]$ & "
                f"{macros['p' + key]}{hcol} \\\\")
    rows_c = [r"\multicolumn{5}{l}{\emph{The one pre-registered test}}\\",
              trow(r"\textbf{Heavy Claude users}", "CHeavy"),
              r"\multicolumn{5}{l}{\emph{Other groups (Holm-adjusted)}}\\",
              trow("All Claude users", "CAll", True), trow("Light Claude users", "CLight", True),
              trow("Other-AI users (placebo)", "COther", True),
              r"\multicolumn{5}{l}{\emph{Heavy users, other checks}}\\",
              trow("Incident hour and next three", "CCatch"), trow("Critical incidents", "CCrit"),
              trow("Major incidents", "CMajor"), trow("claude.ai-only incidents (placebo)", "CApp"),
              trow("GitHub Copilot incidents (placebo)", "CCop")]
    tab_c = r"""\begin{table}[t]\centering\small
\caption{Test on new data, October 2025 to August 2026}\label{tab:confirm}
\begin{tabular}{lrcrr}\toprule
 & Effect & Placebo 95\% range & Perm.\ $p$ & Holm $p$\\\midrule
""" + "\n".join(r_ for r_ in rows_c if r_) + r"""
\bottomrule\end{tabular}
\begin{minipage}{.95\linewidth}\footnotesize\vspace{3pt}
Notes: The test was fixed in a plan committed and pushed before any outcome from this period was computed. Developers are grouped once, from the 28 days before 8 October 2025 (heavy: 40 or more tagged commits; light: 1--39). Outcome: log pushes per group member minus the same for developers with no AI markers, hourly. Effect: sum of the incident-hour and next-hour coefficients on major or critical incidents touching the API or Claude Code, $\times100$, with date and hour-of-week fixed effects; 1{,}000 re-datings.
\end{minipage}\end{table}
"""
    (TEXOUT / "tab_confirm.tex").write_text(tab_c)
    m_ = re.search(r"\| Leads -2,-1 jointly zero[^|]*\|[^|]*\|[^|]*\| ([\d.]+) \|", txt)
    if m_:
        macros["pCLeads"] = m_.group(1)

# ---- Absolute values, for sentences that say "fall by" or "less" ----
macros["evZeroAbs"] = macros["evZero"].lstrip("-")
if "effCHeavy" in macros:
    macros["effCHeavyAbs"] = macros["effCHeavy"].lstrip("-")

# ---- Data facts quoted in the text ----
macros["nBadHours"] = str(len(F.drop_bad_hours(F.hourly_series(keep_bad=True))[1]))
by_month = s.groupby(s.ts.dt.month).claude.mean()
macros["taggedJun"] = f"{round(by_month.loc[6], -2):.0f}"
macros["taggedAug"] = f"{round(by_month.loc[8], -2):.0f}"
heavy_share = (m.cpm_claude_heavy * m.members_claude_heavy).sum() / (m.cpm_claude_user * m.members_claude_user).sum()
macros["heavyShareTagged"] = f"{100 * heavy_share:.0f}"
if cf.exists():
    m_ = re.search(r"\((\d+) under-recorded hours dropped\)", txt)
    macros["cBadHours"] = m_.group(1)

# ---- Further checks (output/results_checks.md) ----
ck = OUT / "results_checks.md"
if ck.exists():
    for key, lab in [("ChkValid", "Re-dated only within the sample"), ("ChkNoCtrl", "No control for listed commits"),
                     ("ChkValidHeavy", "Heavy users' pushes, re-dated only within")]:
        e, lo, hi, p = perm_row(lab, "results_checks.md")
        macros[f"eff{key}"], macros[f"p{key}"] = f"{e:.1f}", f"{p:.3f}"
        macros[f"lo{key}"], macros[f"hi{key}"] = f"{lo:.1f}", f"{hi:+.1f}"
        macros[f"p{key}Txt"] = "p<0.001" if p == 0 else f"p={p:.3f}"   # 1,000 draws: 0 means below 0.001
    macros["keptMean"] = re.search(r"on average ([\d.]+) of", ck.read_text()).group(1)


# ---- Heavy users' push gap against the no-replacement benchmark (-tau*|pi|, 2025), from saved placebo draws ----
def bench_p(path, bench):
    """Two-sided permutation p for H0: effect = bench, using the placebo draws as the null distribution of the error."""
    d = pd.read_csv(path)
    return np.mean(np.abs(d.draw.values) >= abs(d.actual.iloc[0] - bench))


bench = -float(macros["onlyTaggedHeavy"])
if (OUT / "perm_draws_heavy.csv").exists():
    macros["pBench"] = f"{bench_p(OUT / 'perm_draws_heavy.csv', bench):.3f}"
if (OUT / "perm_draws_confirm.csv").exists():
    macros["pCBench"] = f"{bench_p(OUT / 'perm_draws_confirm.csv', bench):.3f}"
    # rigor audit (2026-12-07): the same test against the benchmark from the extended 2025 sample
    if "onlyTaggedHeavyExt" in macros:
        macros["pCBenchExt"] = f"{bench_p(OUT / 'perm_draws_confirm.csv', -float(macros['onlyTaggedHeavyExt'])):.3f}"

tex ="% Auto-generated by code/export_numbers.py. Do not edit by hand.\n" + "".join(
    f"\\newcommand{{\\{k}}}{{{v.replace(',', '{,}')}}}\n" for k, v in macros.items())
(TEXOUT / "numbers.tex").write_text(tex)
