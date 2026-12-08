# Reproduce the AI-outage analysis.
#   make data      : download GH Archive Jun-Sep 2025 (~270 GB streamed, ~0.5 GB kept), build hourly summaries
#   make panels    : build data/derived/{hourly_series,group_hour_panel}.csv from the hourly summaries
#   make data-ext  : also download Feb 17 - May 31 2025 (extended sample)
#   make results-ext: permutation + robustness on 24 Feb - 30 Sep 2025
#   make results   : all estimates and figures (uses committed derived panels; no download needed)
#   Paper numbers (output/tex) need results-ext, confirm, results (in that order) and audit; export_numbers.py runs at the end of results and confirm.
PY ?= python3

.PHONY: data data-ext data-conf panels panels-conf results results-ext confirm audit dependence bigai all
all: results

data:
	bash code/fetch_full.sh

data-ext:
	bash code/fetch_full.sh code/hours_ext.txt

data-conf:
	bash code/fetch_full.sh code/hours_conf.txt

panels:
	$(PY) code/build_groups.py
	rm -f data/derived/hourly_series.csv
	AO_REBUILD=1 $(PY) -c "import sys; sys.path.insert(0,'code'); import analyze_full as F; F.hourly_series()"

results:
	$(PY) code/analyze_full.py
	$(PY) code/analyze_groups.py
	$(PY) code/fig_pooled.py
	$(PY) code/permutation.py
	$(PY) code/robustness.py
	$(PY) code/checks.py
	$(PY) code/fig_paper.py
	$(PY) code/export_numbers.py

# Extended sample: Claude Code launch (24 Feb 2025) to 30 Sep 2025; outputs tagged _ext
results-ext:
	AO_START=2025-02-24 AO_TAG=_ext $(PY) code/permutation.py
	AO_START=2025-02-24 AO_TAG=_ext $(PY) code/robustness.py

# Confirmation sample (docs/confirmation_plan.md): frozen cohorts, Oct 2025 - Aug 2026
panels-conf:
	$(PY) code/build_cohort.py
	rm -f data/derived/hourly_series.csv
	AO_REBUILD=1 $(PY) -c "import sys; sys.path.insert(0,'code'); import analyze_full as F; F.hourly_series()"

confirm:
	$(PY) code/confirm.py
	$(PY) code/fig_paper.py
	$(PY) code/export_numbers.py

# Rigor-audit checks of the confirmation result (2026-12-07; not part of the plan): intervals, pre-start hours,
# catch-up, window and fixed-effect sensitivity, posting delays, end-of-window coverage; audit_review.py: the outside
# review's checks (every registered test with inverted permutation intervals, re-timed incidents, release days, AWS,
# placebo pre-periods, hours -24..+24, heavy vs light, intensity, own working hours, flagged automated accounts)
audit:
	$(PY) code/audit_checks.py
	$(PY) code/audit_onset.py
	$(PY) code/audit_shifts.py
	$(PY) code/audit_capped.py
	$(PY) code/audit_round3.py
	test -f data/derived/actor_pushes.csv.gz || $(PY) code/build_actor_panel.py
	$(PY) code/audit_review.py
	$(PY) code/fig_paper.py

# Dependence ratio (2026-12-08; not part of the plan): needs the registered draws (confirm) and actor_class.csv (audit)
dependence:
	cd code && $(PY) dependence_ratio.py
	cp output/tex/numbers_dependence.tex paper/

# BIG.AI referee checks (2026-12-08; post hoc, not part of the plan): GitHub/cloud common-shock calendar, each group's
# own series, within-quarter re-dating, pooled vs tercile estimates, cumulative effects, time-zone proxy, Holm without
# the placebo group. Needs actor_pushes.csv.gz (audit) and data/status/cloud_major_incidents.csv
bigai:
	test -f data/derived/actor_pushes.csv.gz || $(PY) code/build_actor_panel.py
	cd code && $(PY) audit_bigai.py
	cp output/tex/numbers_bigai.tex paper/
