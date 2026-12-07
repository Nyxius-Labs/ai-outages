# Data and code availability

## Statement for the paper (paste after the conclusion or in a footnote on the title page)

> All data used in this paper are public. GitHub activity comes from GH Archive (https://www.gharchive.org), which records every public GitHub event in hourly files; we use the files from 17 February 2025 to 15 August 2026. Incidents come from the public status-page histories of Anthropic (status.claude.com) and GitHub (githubstatus.com), downloaded on 2-3 December 2026. The replication repository (https://github.com/Nyxius-Labs/ai-outages) contains all code, the downloaded incident records, and the hourly panels derived from GH Archive, which hold counts by group and hour and no account identifiers. With these files, `make results-ext confirm results` reproduces every estimate, table, figure and number in the paper without downloading anything. Rebuilding the panels from the raw GH Archive files takes about 270 GB of downloads for the 2025 sample, and more for the October 2025 to August 2026 sample, but no account, key or payment. The plan for the test in Section 5 is `docs/confirmation_plan.md` in the same repository, committed and pushed to the public repository at 02:41 UTC on 3 December 2026 (commit 17e3ff7).

Before using this paragraph, confirm the last sentence against the final history (the push is in the repository's public event feed, which GitHub keeps for 90 days; GH Archive did not capture it), and archive a release on Zenodo so the statement can cite a DOI instead of a branch (see `CHECKLIST.md`).

## Replication README section (draft for `README.md` on `main`)

```markdown
## Replication

### Requirements
Python 3.11 or later and the packages in `requirements.txt` (numpy, pandas, scipy,
statsmodels, matplotlib; orjson is optional and only speeds up the download step).
`pip install -r requirements.txt`. No credentials are needed.

### From the committed data (no download)
    make results-ext   # extended sample, 24 Feb - 30 Sep 2025: permutation tests and further checks (outputs *_ext)
    make confirm       # pre-registered test on Oct 2025 - Aug 2026 (reads data/derived/cohort_hour_panel.csv)
    make results       # main sample: estimates, figures, permutation tests, further checks,
                       # then code/export_numbers.py writes output/tex/numbers.tex and tab_*.tex
Run them in this order: `export_numbers.py`, the last step of `make results`, reads the outputs of the
other two. Copy `output/tex/*` and `figures/fig_*_paper.pdf` to the `paper-draft` branch to update the paper.

### From raw GH Archive (hours to days; disk use stays small)
    make data          # 1 Jun - 30 Sep 2025 (2,928 hourly files, about 270 GB streamed)
    make data-ext      # 17 Feb - 31 May 2025 (2,496 files)
    make data-conf     # 1 Oct 2025 - 15 Aug 2026 (7,656 files)
    make panels        # rolling 7-day developer groups -> data/derived/group_hour_panel.csv, hourly_series.csv
    make panels-conf   # frozen cohorts -> data/derived/cohort_hour_panel.csv
Each hourly file is downloaded from https://data.gharchive.org/, reduced to per-account counts
(numeric account ID, pushes, commits, Claude-tagged and other-AI-tagged commits) in
`data/hourly_full/`, and deleted. `data/hourly_full/` (about 0.5 GB for 2025) is not committed.

### Data sources and files
| Source | What | Where in the repo | Retrieved |
|---|---|---|---|
| GH Archive, https://www.gharchive.org | Hourly public GitHub events (PushEvent payloads) | Not stored raw; derived hourly panels in `data/derived/` | Downloaded by `code/fetch_full.sh` |
| Anthropic status page, https://status.claude.com | Incident history: start, end, impact, affected components | `data/status/anthropic_history_*.json`, `claude_history_2026/`, `claude_incidents/` | 2-3 Dec 2026 |
| GitHub status page, https://www.githubstatus.com | Incident history (Copilot placebo; GitHub-outage check) | `data/status/github_incidents/` and history pages | 2-3 Dec 2026 |
| This study | Incidents used, by sample | `output/incidents_used.csv`, `output/copilot_incidents_used.csv` | generated |

### Known gaps in the source data
- GitHub removed commit messages from public push events from 2025-10-08 17:00 UTC, so Claude tags
  cannot be counted after that hour.
- GH Archive recorded almost nothing from 2025-10-08 17:00 to 2025-10-14 and its coverage collapses after
  mid-August 2026. Three hourly files are missing in 2025, including 17:00-18:00 UTC on 12 June 2025.
- Hours with fewer than half the median pushes of the surrounding week are dropped by rule.
```

## Licence status of the data and code

| Item | Licence | What this means |
|---|---|---|
| Code in the repository | **None yet.** There is no `LICENSE` file, so by default others may read it but not reuse it. | Add a licence before circulating the paper (see `CHECKLIST.md`). MIT for code is the usual choice. |
| GH Archive data | GH Archive's site states no licence for the data. The data are GitHub's public events API output. GitHub's Acceptable Use Policies allow researchers to use "public, non-personal information from the Service for research purposes, only if any publications resulting from that research are open access" (https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies). | Use is allowed for this research on two conditions: (1) the publications must be open access, so keep a public arXiv/SSRN version and pick journals that allow it or pay for open access; (2) only non-personal information should be republished. The repository meets (2): the committed panels are counts by group and hour, and the per-account files (numeric IDs only) are not committed. Do not add them. |
| Status-page incident records (Anthropic, GitHub) | No licence stated on either status page; they are published by the companies on Atlassian Statuspage. | Facts such as times and impact levels are generally not protected, but the incident descriptions are the companies' text. Redistributing the raw JSON in a public repository is common practice and low risk. To be careful, keep the files (they are needed to reproduce the incident list exactly) and add a note in the README that they are copies of public status pages, owned by the respective companies, included for replication only. The README already says "Status-page incident data (c) the respective providers". |
| Derived panels in `data/derived/` | Yours to licence. | CC BY 4.0 is the usual choice for derived research data. |

Suggested `LICENSE` setup: `LICENSE` (MIT) for code; a `data/LICENSE.md` that says derived panels are CC BY 4.0, GH Archive-derived data are also subject to GitHub's terms, and `data/status/` contains copies of public status pages owned by Anthropic and GitHub.
