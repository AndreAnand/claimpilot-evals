.PHONY: install all decision redteam promptfoo-tests test lint

install:        ## needs ../claimpilot-agent
	pip install -e ../claimpilot-agent -e '.[dev]'

all:            ## every eval layer against the live stack (or use `make evals` in claimpilot-platform)
	sh scripts/run-all.sh

decision:
	python -m claimpilot_evals.decision_eval

redteam:
	python -m claimpilot_evals.redteam

promptfoo-tests:  ## regenerate promptfoo/tests.yaml from the golden set
	python -m claimpilot_evals.promptfoo_tests

test:
	pytest -q

lint:
	ruff check .
