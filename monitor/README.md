# AI reliability monitor

A daily record of the incidents AI providers post on their public status pages, and the data
behind the page at nyxius.io/ai-reliability/. It accompanies the paper *When the Model Goes Down:
AI Outages and Software Output*, which uses Claude's status-page incidents as shocks.

```bash
python3 monitor/build.py            # daily refresh: recent feeds + stored history -> site/data.json
python3 monitor/build.py --full     # walk every history page again (first run or repair; ~30 min)
python3 monitor/build.py --offline  # recompute metrics from the store, no network
python3 monitor/build.py --site-out ../nyxius-labs/ai-reliability/data.json   # also copy to the site
python3 monitor/check_paper.py path/to/numbers.tex   # paper_estimates.json matches the paper
```

Standard library only (Python 3.10+). Requests use the User-Agent `research-monitor/0.1` and pause
between calls. The first full run reuses the paper's snapshot in `data/status/` for Claude and GitHub.

## Files
```
build.py              fetch -> store -> metrics -> site/data.json (one command)
sources.py            one fetcher per status-page platform; normalises to one record per incident
providers.py          the pages, the "API or coding product" rule and severity definition for each,
                      and the providers we could not include (with reasons)
metrics.py            monthly counts and hours, time to resolve, share of hours with a major or
                      critical incident, time-of-week heatmap, 90-day and 365-day tables
paper_estimates.json  the paper's numbers used on the page (checked by check_paper.py)
data/incidents.json   the store: every incident, all providers (committed; the daily job builds on it)
data/incidents.csv    the same as a tidy table
data/sources.json     per page: platform, coverage start, last fetch result
data/raw/             per-incident Statuspage JSON cache (gitignored)
site/data.json        what the page loads
.github-workflow-example.yml   daily job for the site repo (not enabled)
```

## Record fields
`provider, incident_id, title, impact (none/minor/major/critical/unknown), impact_raw, components,
start, end, duration_hours, status, api_coding, in_scope, url`. Times are UTC. `in_scope` is false
for GitHub incidents that do not touch Copilot and Google Cloud incidents that do not touch an AI
product; the metrics drop those rows.

## Coverage
| Page | Platform | History |
|---|---|---|
| Anthropic (status.claude.com) | Statuspage | full, from 2023-01-01 (the `--since` default) |
| OpenAI (status.openai.com) | incident.io | full, from 2023-01-01 |
| GitHub Copilot (githubstatus.com) | Statuspage | full, from 2023-01-01, Copilot components only |
| Groq, Perplexity, Cohere | incident.io | full, from each page's start |
| DeepSeek (status.deepseek.com) | Flashduty | full, from February 2024 |
| Mistral (status.mistral.ai) | Statuspage-compatible feed | last 50 incidents; history page blocked |
| xAI and Cursor (status.x.ai) | compat feed + RSS | from September 2026 (status.cursor.com redirects here) |
| OpenRouter (status.openrouter.ai) | Datadog, RSS only | recent incidents only, no severity |
| Google Cloud AI (status.cloud.google.com) | incidents.json | only what Google publishes there (8 incidents across all of Google Cloud since Feb 2026) |

Not included: Together AI (Better Stack uptime monitors, almost no posted incidents) and Google AI
Studio (no public feed). See `MISSING` in providers.py.

## Comparability
Providers self-report. They choose what to post, when to open and close an incident, and how severe
it is, on different scales. Counts measure reporting, not uptime, and the page avoids rankings.
Hour-based measures count overlapping incidents once and cap a single incident at 72 hours.
