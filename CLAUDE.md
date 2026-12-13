# CLAUDE.md: claimpilot-evals (Stage 5: Prove)

## Rules
- **Never change a golden label or a threshold to make a run pass.** Investigate the mismatch; record the decision in the report or `docs/eval-policy.md`.
- Safety metrics come from the procedure text, not just from labels (see finding #1 in README).
- Held-out attacks are single-use. If one influences a design change, add a new held-out set.
- Reports in `reports/` are evidence: regenerate them with `make evals` / `make promptfoo`; keep "before" runs when a finding leads to a fix.
- Evals must run without an API key. LLM-judge metrics are optional extras, skipped when no key is set.

## Commands
`make evals` · `make promptfoo` · `make golden` (from claimpilot-platform) · locally `sh scripts/run-all.sh`
