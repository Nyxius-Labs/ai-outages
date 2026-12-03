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
    for kind, l1, lw in [("Tagged commits per member ($\\pi$)", fs_, wfs), ("Pushes vs.\\ controls ($\\rho$)", rf_, wrf)]:
        body.append(f"{name if kind.startswith('Tagged') else ''} & {kind} & {cellp(l1, 'results_permutation.md')} & "
                    f"{cellp(l1, 'results_permutation_ext.md')} & {cellp(lw, 'results_permutation_ext.md') if lw else '& '} \\\\")
body.append(f"Other-AI users (placebo) & Pushes vs.\\ controls & {cellp('Other-AI users', 'results_permutation.md')} & "
            f"{cellp('Other-AI users', 'results_permutation_ext.md')} & & \\\\")
tab_g = r"""\begin{table}[t]\centering\small
\caption{Incidents and developer output: within-hour comparison with non-AI developers}\label{tab:groups}
\resizebox{\linewidth}{!}{\begin{tabular}{llrrrrrr}\toprule
 & & \multicolumn{2}{c}{Jun--Sep, OLS} & \multicolumn{2}{c}{Feb--Sep, OLS} & \multicolumn{2}{c}{Feb--Sep, WLS}\\
Group & Outcome & effect & $p$ & effect & $p$ & effect & $p$\\\midrule
""" + "\n".join(body) + r"""
\bottomrule\end{tabular}}
\begin{minipage}{.97\linewidth}\footnotesize\vspace{3pt}
Notes: Effects are the sum of coefficients at lags 0 and 1 on pooled exposure to major/critical incidents touching the API or Claude Code, in log points; permutation $p$-values from 1{,}000 re-datings. Groups are formed from each developer's previous 168 hours. $\pi$: $\log$ of (Claude-tagged commits $+1$) per group member. $\rho$: $\log$ pushes per member of the group minus the same for developers with no AI markers, same hour. Date and hour-of-week fixed effects. WLS weights hours by lagged group size. The extended sample starts at Claude Code's research preview (24 February 2025), when groups were small.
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
tab = r"""\begin{table}[t]\centering\small
\caption{Claude-trailer commits by incident severity and scope}\label{tab:severity}
\begin{tabular}{lr rr rr rr}\toprule
 & Hours & \multicolumn{2}{c}{1 h before} & \multicolumn{2}{c}{Incident hour} & \multicolumn{2}{c}{1 h after}\\
Incident type & exposed & coef. & (SE) & coef. & (SE) & coef. & (SE)\\\midrule
""" + "\n".join(body) + r"""
\bottomrule\end{tabular}
\begin{minipage}{.95\linewidth}\footnotesize\vspace{3pt}
Notes: Hourly regression of $\log(1+\text{Claude-trailer commits})$ on incident exposure (share of the hour covered), by severity $\times$ scope, with two leads and three lags of each, $\log(1+\text{listed commits})$, date and hour-of-week fixed effects. Coefficients $\times 100$ (log points). Newey--West SEs (24 lags) in parentheses; with few exposed hours these are unreliable, which is why the main text uses permutation inference. Excludes the 12 June 2025 Google Cloud outage.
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
                rows.append(f"{c[0]} & ${c[1].replace('%', '')}$ & $[{c[2].strip('[]')}]$ & {c[3]} \\\\")
            else:
                jl = c
        if line.startswith("Range of estimates:"):
            lo_, hi_ = re.findall(r"[-+]?\d+\.\d+", line)
            macros["looLo"], macros["looHi"] = lo_, hi_
    macros["pLeadsJoint"] = jl[3]
    tex_r = r"""\begin{table}[t]\centering\small
\caption{Robustness of the pooled tagged-commit effect}\label{tab:robust}
\begin{tabular}{lrcr}\toprule
Specification & Effect & Placebo 95\% range & Perm.\ $p$\\\midrule
""" + "\n".join(rows).replace("Main (lags 0+1)", r"\textbf{Main (lags 0+1)}") + r"""
\bottomrule\end{tabular}
\begin{minipage}{.95\linewidth}\footnotesize\vspace{3pt}
Notes: Outcome $\log(1+\text{Claude-tagged commits})$; effect is the sum of the listed coefficients $\times100$. Unless stated, treatment is the pooled exposure to major/critical incidents touching the API or Claude Code and the effect sums lags 0 and 1. Each row re-dates the row's own incidents 500 times. US working hours are 13--23 UTC on weekdays.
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
    def trow(lab, key, holm_=False):
        if f"eff{key}" not in macros:
            return ""
        hcol = f" & {macros.get('holm' + key, '')}" if holm_ else " & "
        return (f"{lab} & ${float(macros['eff' + key]):+.1f}$ & $[{macros['lo' + key]}, {macros['hi' + key]}]$ & "
                f"{macros['p' + key]}{hcol} \\\\")
    rows_c = [r"\multicolumn{5}{l}{\emph{Primary (pre-registered)}}\\",
              trow(r"\textbf{Heavy Claude users' pushes vs.\ controls}", "CHeavy"),
              r"\multicolumn{5}{l}{\emph{Secondary and placebo group (Holm-adjusted)}}\\",
              trow("All Claude users", "CAll", True), trow("Light Claude users", "CLight", True),
              trow("Other-AI users (placebo)", "COther", True),
              r"\multicolumn{5}{l}{\emph{Heavy users, other specifications}}\\",
              trow("Lags 0--3 summed (catch-up)", "CCatch"), trow("Critical incidents only", "CCrit"),
              trow("Major incidents only", "CMajor"), trow("Placebo: claude.ai-only incidents", "CApp"),
              trow("Cross-placebo: GitHub Copilot incidents", "CCop")]
    tab_c = r"""\begin{table}[t]\centering\small
\caption{Confirmation sample: frozen cohorts, October 2025 -- August 2026}\label{tab:confirm}
\begin{tabular}{lrcrr}\toprule
 & Effect & Placebo 95\% range & Perm.\ $p$ & Holm $p$\\\midrule
""" + "\n".join(r_ for r_ in rows_c if r_) + r"""
\bottomrule\end{tabular}
\begin{minipage}{.95\linewidth}\footnotesize\vspace{3pt}
Notes: Specification fixed in a pre-analysis plan committed before the outcome data were analyzed. Cohorts are classified once from the 28 days before 8 October 2025 (heavy: $\geq$40 tagged commits; light: 1--39). Outcome: log pushes per cohort member minus the same for controls, hourly; effect is the sum of lag-0 and lag-1 coefficients on exposure to major/critical incidents touching the API or Claude Code, $\times100$; date and hour-of-week fixed effects; 1{,}000 permutation re-datings.
\end{minipage}\end{table}
"""
    (TEXOUT / "tab_confirm.tex").write_text(tab_c)
    m_ = re.search(r"\| Leads -2,-1 jointly zero[^|]*\|[^|]*\|[^|]*\| ([\d.]+) \|", txt)
    if m_:
        macros["pCLeads"] = m_.group(1)

tex = "% Auto-generated by code/export_numbers.py. Do not edit by hand.\n" + "".join(
    f"\\newcommand{{\\{k}}}{{{v.replace(',', '{,}')}}}\n" for k, v in macros.items())
(TEXOUT / "numbers.tex").write_text(tex)
