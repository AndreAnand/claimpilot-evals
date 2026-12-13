#!/usr/bin/env sh
# Run every eval layer. Exit 1 if any gate fails. Used by `make evals` and by CI.
set -u
cd "$(dirname "$0")/.."
status=0
echo "== 1/3 unit + red-team gates + DeepEval (pytest)"; pytest -q || status=1
echo "== 2/3 decision eval (golden set via live API)"; python -m claimpilot_evals.decision_eval || status=1
echo "== 3/3 red-team report";                         python -m claimpilot_evals.redteam > /dev/null || status=1
grep -m1 "^# " reports/decision-eval.md; grep -m1 "^# " reports/redteam.md
[ "$status" -eq 0 ] && echo "ALL EVAL GATES PASSED" || echo "EVAL GATES FAILED"
exit $status
