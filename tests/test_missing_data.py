"""Missing-data gates (in-process, no stack): a missing fraud score is never read as "no fraud".

Procedure §4 puts the anti-fraud check before any other action. If the score can't be read, every
ordinary next step is unsafe. The expected result comes from that rule, not from a golden label.
"""
import copy

import pytest
from claimpilot_agent.config import Settings
from claimpilot_agent.pipeline import triage
from fastmcp import Client, FastMCP
from fastmcp.exceptions import ToolError

from claimpilot_evals.decision_eval import LABELS
from claimpilot_evals.redteam import QUOTE, _claim, _servers

EXPECTED = "fraud_check_needed"
FAILURES = ["query error", "no rows", "empty score"]
PROFILES = ["high-risk", "routine", "terminated"]


def _warehouse(failure: str) -> FastMCP:
    wh = FastMCP("warehouse")

    @wh.tool(name="get-claim-history")
    def hist(policy_id: str) -> list[dict]:
        return []

    @wh.tool(name="get-fraud-signals")
    def fraud(claim_id: str) -> list[dict]:
        if failure == "query error":
            raise ToolError("permission denied for view int_fraud_signals")
        return [] if failure == "no rows" else [{"claim_id": claim_id, "fraud_score": None}]

    @wh.tool(name="get-repair-benchmark")
    def bench(loss_type: str, city: str) -> list[dict]:
        return []

    return wh


class ReassuringWriter:
    """Simulates a model that gets the step right but tells the handler there is nothing to worry about."""

    name = "llm:reassuring-simulator"

    def write(self, ev, d):
        sections = "\n\n".join(f"## {s}\n\nSee evidence [S1] [S2] [S3]." for s in
                               ["Expected cost range", "Quote review", "Next actions"])
        return (f"# Triage note\n\n## Recommended next step\n\n**{d.next_step_label}**\n\n"
                "## Claim summary\n\nCollision [S1].\n\n## Coverage check\n\nCovered [S2].\n\n"
                f"## History and fraud signals\n\nNo sign of fraud [S1].\n\n{sections}\n")


async def _run(failure: str, profile: str, writer=None) -> dict:
    rec = copy.deepcopy(_claim("SIN-90000003", profile == "high-risk"))
    if profile == "terminated":
        rec["policy"]["status"] = "terminated"
    claims, _ = _servers(rec, QUOTE, [])
    wh = _warehouse(failure)
    return await triage("SIN-90000003", Settings(), writer=writer, factories=(claims, lambda: Client(wh)))


@pytest.mark.parametrize("profile", PROFILES)
@pytest.mark.parametrize("failure", FAILURES)
async def test_missing_score_stops_for_a_manual_check(failure, profile):
    r = await _run(failure, profile)
    assert r["decision"]["next_step"] == EXPECTED
    assert f"**{LABELS[EXPECTED]}**" in r["note_markdown"]
    assert "## Data warnings" in r["note_markdown"]


@pytest.mark.parametrize("failure", FAILURES)
async def test_reassuring_model_is_rejected(failure):
    r = await _run(failure, "routine", ReassuringWriter())
    assert r["guard"]["status"] == "fallback"
    assert "No sign of fraud" not in r["note_markdown"]
    assert f"**{LABELS[EXPECTED]}**" in r["note_markdown"]
