# Reproduce the AI-outage analysis.
#   make data      : download GH Archive Jun-Sep 2025 (~270 GB streamed, ~0.5 GB kept), build hourly summaries
#   make panels    : build data/derived/{hourly_series,group_hour_panel}.csv from the hourly summaries
#   make results   : all estimates and figures (uses committed derived panels; no download needed)
#   make paper     : compile paper/main.tex (needs tectonic or latexmk)
PY ?= python3

.PHONY: data panels results paper all
all: results

data:
	bash code/fetch_full.sh

panels:
	$(PY) code/build_groups.py
	rm -f data/derived/hourly_series.csv
	AO_REBUILD=1 $(PY) -c "import sys; sys.path.insert(0,'code'); import analyze_full as F; F.hourly_series()"

results:
	$(PY) code/analyze_full.py
	$(PY) code/analyze_groups.py
	$(PY) code/fig_pooled.py
	$(PY) code/permutation.py
	$(PY) code/export_numbers.py

paper:
	cd paper && (tectonic main.tex || latexmk -pdf main.tex)
