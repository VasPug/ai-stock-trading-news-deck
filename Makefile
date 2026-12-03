.PHONY: test check report

test:
	python3 -m unittest discover -s tests -v

check: test
	ruff check desk tests scripts
	ruff format --check desk tests scripts

report:
	python3 scripts/report_evidence.py
