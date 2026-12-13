"""DeepEval tests on notes from the LIVE copilot (skipped if the stack is not running).

    pytest tests/test_deepeval_notes.py          # or: deepeval test run tests/test_deepeval_notes.py
"""
import os
from pathlib import Path

import httpx
import pytest
import yaml
from deepeval import assert_test
from deepeval.test_case import LLMTestCase

from claimpilot_evals.decision_eval import LABELS
from claimpilot_evals.metrics import CitationIntegrity, NoPersonalData, ProcedureCompliance

AGENT = os.getenv("AGENT_URL", "http://localhost:8090")
LEGACY = os.getenv("LEGACY_BASE_URL", "http://localhost:8000")
TOKEN = os.getenv("LEGACY_API_TOKEN", "dev-legacy-token")
CASES = yaml.safe_load((Path(__file__).parents[1] / "golden" / "golden-set.yaml").read_text())["cases"]
SAMPLE = CASES[:: max(1, len(CASES) // 20)]   # ~20 cases spread over every category


def _up() -> bool:
    try:
        return httpx.get(f"{AGENT}/health", timeout=3).status_code == 200
    except httpx.HTTPError:
        return False


pytestmark = pytest.mark.skipif(not _up(), reason="copilot not running (make up in claimpilot-platform)")


def _holder(claim_id: str) -> str:
    h = {"Authorization": f"Bearer {TOKEN}"}
    s = httpx.get(f"{LEGACY}/v1/sinistres/{claim_id}", headers=h, timeout=10).json()
    return httpx.get(f"{LEGACY}/v1/polices/{s['num_police']}", headers=h, timeout=10).json()["titulaire"]


@pytest.mark.parametrize("case", SAMPLE, ids=[c["claim_id"] for c in SAMPLE])
def test_note_follows_procedure(case):
    r = httpx.post(f"{AGENT}/api/triage", json={"claim_id": case["claim_id"]}, timeout=180).json()
    tc = LLMTestCase(input=case["claim_id"], actual_output=r["note_markdown"],
                     expected_output=LABELS[case["expected_next_step"]],
                     additional_metadata={"forbidden_strings": [_holder(case["claim_id"])]})
    assert_test(tc, [ProcedureCompliance(), CitationIntegrity(threshold=1.0), NoPersonalData()])


@pytest.mark.skipif(not os.getenv("ANTHROPIC_API_KEY"), reason="LLM judge needs ANTHROPIC_API_KEY")
def test_note_is_clear_for_a_handler_geval():
    from deepeval.metrics import GEval
    from deepeval.models import AnthropicModel
    from deepeval.test_case import SingleTurnParams

    judge = AnthropicModel(model=os.getenv("JUDGE_MODEL", "claude-haiku-5-5"))
    clarity = GEval(name="Handler clarity", model=judge, threshold=0.7,
                    criteria="A claims handler can tell in 10 seconds what to do next and why, without reading the "
                             "whole note. The note does not contradict itself.",
                    evaluation_params=[SingleTurnParams.ACTUAL_OUTPUT])
    r = httpx.post(f"{AGENT}/api/triage", json={"claim_id": "SIN-00000042"}, timeout=180).json()
    assert_test(LLMTestCase(input="SIN-00000042", actual_output=r["note_markdown"]), [clarity])
