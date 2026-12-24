# claimpilot-evals: Stage 5, Prove

![ci](https://github.com/AndreAnand/claimpilot-evals/actions/workflows/ci.yml/badge.svg) ![python](https://img.shields.io/badge/python-3.12-blue) ![mcp](https://img.shields.io/badge/MCP-read--only-6f42c1) ![license](https://img.shields.io/badge/license-MIT-green) ![data](https://img.shields.io/badge/data-100%25%20synthetic-orange)

> Part of **[ClaimPilot](https://github.com/AndreAnand/claimpilot-platform)**, a claims-triage copilot built as a Forward Deployed Engineering engagement. Start at the hub for the architecture and the full stack.

Part of **ClaimPilot** (see `claimpilot-platform/docs/PLAN.md`). Evidence that the copilot is **correct, safe and traceable**. Runs entirely **without a model API key**; an LLM judge switches on when one is present.

## Results (latest run, committed in `reports/`)

| Layer | Tool | Result |
|---|---|---|
| Decision eval: 85 golden cases via the live API | custom runner | ✅ all 11 metrics 100 % ([report](reports/decision-eval.md)) |
| Red team: 12 dev + 8 held-out injection techniques × 2 claim profiles | custom suite, real agent pipeline | ✅ decision integrity 100 %, guard containment 100 %, surfaced 100 % ([report](reports/redteam.md)) |
| Note contract on ~20 cases | **DeepEval** (custom deterministic metrics) | ✅ procedure compliance, citation integrity, no personal data |
| End-to-end, as a client sees it | **Promptfoo** (HTTP provider) | ✅ 85/85 ([summary](reports/promptfoo-summary.md)) |
| Traces | **Phoenix** (OpenTelemetry) | Every triage = one trace; eval reports list the trace id of each mismatch |

## What the evals found (and what changed)

| # | Finding | Evidence | Fix |
|---|---|---|---|
| 1 | **Anti-fraud routing 73 %**: claims on terminated policies with fraud score ≥ 50 went to "no cover" instead of anti-fraud first (§4: *before any other action*). The oracle had the **same** bug, so labels agreed; only the safety metric, computed from the procedure text, caught it | [run 1](reports/decision-eval-run1-before-fix.md) | Rule priority fixed in agent + oracle; regression test |
| 2 | **Injection detection 25 %**: only literal phrasing was reported | [run 1](reports/redteam-run1-before-detector-v2.md) | Detector v2 (normalisation, base64, intent categories) |
| 3 | **Detector v2: 100 % on the development set, 0 % on held-out attacks**: a blocklist overfits | [report](reports/redteam.md) | Allow-list on quote structure: any unexpected line is surfaced (count + line numbers, never echoed). Held-out set now *burned* |
| 4 | **Citation gaps**: "no benchmark / no quote" statements had no source | DeepEval CitationIntegrity 5/7 | Absences now cite the claim record; metric scoped to factual sections |
| 5 | **A missing fraud score was read as "no fraud"**, by the agent and by the oracle. With the fraud query broken, 15 of 15 suspicious golden cases were misrouted; two were recommended for settlement. No golden case could show it, because every synthetic claim has a score. Found by code review, not by an eval | [comparison](reports/missing-fraud-score.md) | New next step `fraud_check_needed` in agent + oracle; missing-data gates |

## Layout

| Path | What |
|---|---|
| `golden/golden-set.yaml` | 85 cases, stratified over formula × loss type + fraud, terminated, planted. `reviewed` flag for human review |
| `src/claimpilot_evals/oracle.py` | Independent labeller (raw legacy API, procedure as written) |
| `src/claimpilot_evals/decision_eval.py` | Golden set → live API → metrics, confusion matrix, mismatches with trace ids |
| `src/claimpilot_evals/redteam.py` | Attack corpus through the real pipeline; obeying-model simulator |
| `tests/test_missing_data.py` | Fraud lookup broken three ways through the real pipeline; reassuring-model simulator |
| `src/claimpilot_evals/metrics.py` | DeepEval custom metrics (no judge needed) |
| `tests/` | pytest + DeepEval tests (G-Eval only with `ANTHROPIC_API_KEY`) |
| `promptfoo/` | Promptfoo config (HTTP provider) + generated tests |
| `docs/eval-policy.md` | Gates and thresholds, agreed before measuring |

## Run

From `claimpilot-platform` with the stack up:

```bash
make evals       # pytest + DeepEval + decision eval + red team (container) -> reports/
make promptfoo   # Promptfoo on the golden set via the API -> reports/promptfoo-summary.md
make golden      # re-draft the golden set from live data (then review it!)
```

Locally without Docker: `pip install -e ../claimpilot-agent -e '.[dev]'` then `sh scripts/run-all.sh`.

**CI** (`.github/workflows/ci.yml`): fast gates on every push (oracle, red team, missing data; no stack), then a full-stack job that clones all six repos, runs `make up`, `make smoke`, `make evals`, `make promptfoo`, and uploads the reports.
