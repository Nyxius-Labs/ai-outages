> **Superseded (2026-12-02):** these pilot notes predate excluding the 12 Jun 2025 Google Cloud outage. With it excluded (main spec), the tagged-commit effect is −12.7 log points (p = 0.019) and the Claude-users output gap is −5.3 (p = 0.26, not significant). See `output/results_permutation.md` and `paper/main.tex`.

# Pilot 2: when Claude goes down, what happens on GitHub?

**Verdict (2026-12-02): PASSES the kill test, with the full-panel design.** The single-event design failed; the pooled design shows a clear first stage.

## Data (all free)
- **GH Archive** hourly PushEvents, 1 Jun–30 Sep 2025 (2,925 of 2,928 hours; 3 hours are missing upstream, including 2 during the 12 Jun 2025 Google Cloud outage).
  - Each hour is streamed through `process_hour.py` into per-actor counts: pushes, commits, commits with a Claude Code trailer (`Co-Authored-By: Claude` / `Generated with Claude Code`), and commits with other-AI trailers (Copilot, Codex, Cursor, Gemini, Aider).
  - Raw files are deleted after processing. Summaries are in `data/hourly_full/`.
- **status.claude.com** incident history (Statuspage API): 198 incidents with start/resolve times, impact level and affected components. 136 fall inside the window with duration ≤48h.
- **githubstatus.com** Copilot incidents (18), used as a cross-placebo.
- **Hard limit:** GitHub removed commit messages from public PushEvents in about October 2025, so trailer-based measurement ends then. Push counts continue.
  - GH Archive's newest hours (Nov 2026) contain no PushEvents at all, so its recent coverage looks broken. Check before extending.

## Designs and results

### A. Single-event pilot (`analyze.py`, `output/results.md`): FAILED as a design
Two clean outages (1 Jul, 21 Aug 2025) vs the same hours ±1 week. Claude-tagged commits fell only 5–11%, inside normal hour-to-hour noise. Most "major" incidents are partial error-rate spikes, and Claude Code retries automatically. The 12 Jun event was dropped because it was the Google Cloud outage, a common shock.

### B. Full panel, all incidents (`analyze_full.py`, `output/results_full.md`)
Hourly log Claude-trailer commits on incident exposure by severity × scope, with leads and lags, date FE, hour-of-week FE and log total commits. Same-hour effects:

| Incident type | Same-hour effect (log points) |
|---|---|
| Critical, API/Code | −64 (SE 44, 7 hours) |
| Major, API/Code | −12 (SE 6, 61 hours) |
| Minor | ≈ 0 |
| claude.ai-only (consumer app) | ≈ 0 (built-in placebo) |
| Copilot incidents | ≈ 0 |

The effect rises with severity. Other-AI commits don't respond to major Claude incidents.

### C. Pooled test with permutation inference (`permutation.py`, `fig_pooled.py`): the headline
Pre-specified treatment: major or critical Claude incidents touching the API or Claude Code (28 incidents, 68 exposed hours). Inference comes from re-dating every incident to the same weekday and hour in a random other week, which suits rare shocks better than HAC.
- **Claude-tagged commits:** −18.4% in the outage hour; the placebo 95% range is −8.3% to +12.7%. Summed over the outage hour and the next, the effect is −19.9 log points, permutation p = 0.001.
- **No catch-up in hours +1 to +4.** Every coefficient is within ±3%.
- **Placebo outcome, other-AI commits:** −6.8 log points, p = 0.32.
- **Leads:** one of three leads (hour −2, +10.5%) sits just above its band (+9.8%). That is about the one chance exceedance expected among 7 non-outage coefficients, but it must be reported.
- Figure: `figures/fig_headline_pooled.png`.

### D. Developer-group design (`build_groups.py`, `analyze_groups.py`, `permutation.py`)
Each hour, developers are classified on the *previous 7 days only*: Claude users (about 3k in June → 14k in late Aug), other-AI users (about 6.5k), and non-AI controls (about 1.4M). The outcome is the within-hour gap in pushes per member, Claude users vs controls, with zeros included.
- Point estimates: −7% (major) and −36% (critical) in the outage hour; the placebo group ≈ 0 for major incidents.
- HAC SEs in this regression are numerically degenerate (about 290 FE dummies with rare treatment hours). Use the permutation p-values in `output/results_permutation.md`. **[Fill in when the permutation run finishes.]**

## What's defensible to say now
1. Status-page incidents that hit the API or Claude Code produce a sharp, short drop in Claude Code-tagged commits pushed to GitHub, about 18% in the incident hour. Placebos (claude.ai-only incidents, Copilot incidents, other-AI commits, re-dated incidents) don't show it.
2. The drop scales with severity (critical > major > minor ≈ 0).
3. Tagged commits aren't made up in the following 4 hours.

## What's not yet defensible
- **"Output lost".** The tagged-commit drop could be substitution to untagged work, manual coding or other tools. Design D (total pushes of Claude users vs controls) is the test.
- **Magnitudes per developer, or welfare.** A status-page "major" incident is a partial outage of unknown depth, so the estimate is an intent-to-treat effect of an *announced incident*, not of losing the tool. Scaling needs a measure of depth, e.g. error rates from third-party monitors.

## Next steps toward the paper
1. **Extend the window back** to May 2025 (Claude Code GA) and earlier, for more incidents. Also add OpenAI/Codex incidents with Codex-trailer commits for a second, independent first stage.
2. **Depth of outage:** collect third-party uptime data, or use the share of Claude commits that vanish as a first stage, then instrument developer output with incident exposure. That gives an IV estimate of the elasticity of output to AI availability.
3. **Heterogeneity:** heavy vs light Claude users (trailer share in the prior week), repo type, language, solo vs team repos, time of day (US vs EU/Asia working hours).
4. **Longer horizon:** catch-up over 24–48 hours (day-level outcomes), and whether long outages shift developers to other tools (did other-AI trailers rise among Claude users afterwards?).
5. **Post-Oct-2025:** commit messages are gone, but push counts of developers *classified before October* still work for the intensive margin through 2026, if GH Archive coverage holds. Check its completeness first.
6. Pre-register the pooled spec (treatment definition, lags 0–1, permutation inference) before running anything new.
