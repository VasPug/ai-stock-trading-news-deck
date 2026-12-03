.PHONY: test check report profitability experiments

test:
	python3 -m unittest discover -s tests -v

check: test
	ruff check desk tests scripts
	ruff format --check desk tests scripts
	python3 scripts/report_profitability.py --check
	python3 scripts/report_experiments.py --check

report:
	python3 scripts/report_profitability.py
	python3 scripts/report_experiments.py
	python3 scripts/report_evidence.py

profitability:
	python3 scripts/report_profitability.py

experiments:
	python3 scripts/report_experiments.py
