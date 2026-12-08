PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
BOOTSTRAP_PYTHON ?= python3.12
OUT ?= outputs
ZIP ?= data/raw/articles.zip

.PHONY: setup reproduce full research research-cohorts test
setup:
	$(BOOTSTRAP_PYTHON) -m venv .venv
	.venv/bin/python -m pip install -r requirements.txt
reproduce:
	$(PYTHON) scripts/analyze.py data/articles-sample.npz --name sample --out "$(OUT)"
	$(PYTHON) scripts/compare_figure3a.py --out "$(OUT)/figure3a-comparison.csv"
	$(PYTHON) scripts/bootstrap_sample.py --out "$(OUT)"
	$(PYTHON) scripts/report.py --out "$(OUT)"
full:
	mkdir -p data/raw
	test -s "$(ZIP)" || curl -fL --retry 2 https://dataverse.harvard.edu/api/access/datafile/10296408 -o "$(ZIP).part" && { test -s "$(ZIP)" || mv "$(ZIP).part" "$(ZIP)"; }
	$(PYTHON) scripts/prepare.py "$(ZIP)" --full data/raw/full.npz
	$(PYTHON) scripts/analyze.py data/raw/full.npz --name full --out "$(OUT)"
	cp "$(OUT)/full-summary.csv" data/population-summary.csv
	cp "$(OUT)/full-reference.json" data/population-reference.json
	$(PYTHON) scripts/notebook_comparison.py data/raw/full.npz
	$(MAKE) reproduce PYTHON="$(PYTHON)" OUT="$(OUT)"
research:
	$(PYTHON) scripts/research.py
research-cohorts:
	$(PYTHON) scripts/run_codex.py --study cohorts
test:
	$(PYTHON) -m unittest discover -s tests
