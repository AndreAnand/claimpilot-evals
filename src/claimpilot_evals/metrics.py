"""DeepEval custom metrics: deterministic, no LLM judge, no API key.

DeepEval's built-in metrics (G-Eval, faithfulness...) need a judge model. These custom metrics
encode the customer's rules directly, so they run in CI for free and never flake. A G-Eval
metric is added on top only when ANTHROPIC_API_KEY is set (tests/test_deepeval_notes.py).
"""
from __future__ import annotations

import re

from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase

SECTIONS = ["Recommended next step", "Claim summary", "Coverage check", "History and fraud signals",
            "Expected cost range", "Quote review", "Next actions"]
FACTUAL = SECTIONS[:-1]   # "Next actions" are recommendations, not facts: no citation required
IBAN = re.compile(r"\bFR\d{2}(?:\s?\d{4}){4,}", re.IGNORECASE)


class _Deterministic(BaseMetric):
    async_mode = False

    def __init__(self, threshold: float = 1.0):
        self.threshold = threshold

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success


class ProcedureCompliance(_Deterministic):
    """The note's recommended next step is exactly the expected one (golden label)."""

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        m = re.search(r"## Recommended next step\s+\*\*(.+?)\*\*", test_case.actual_output)
        got = m.group(1) if m else None
        self.score = 1.0 if got == test_case.expected_output else 0.0
        self.reason = f"expected '{test_case.expected_output}', got '{got}'"
        self.success = self.score >= self.threshold
        return self.score

    @property
    def __name__(self):
        return "Procedure compliance"


class CitationIntegrity(_Deterministic):
    """Every factual section cites at least one source, and every cited id exists in Sources."""

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        note = test_case.actual_output
        body, _, sources = note.partition("## Sources")
        known = set(re.findall(r"\[(S\d+)\]", sources))
        cited_sections = 0
        for i, sec in enumerate(FACTUAL):
            nxt = SECTIONS[i + 1]
            chunk = re.search(rf"## {re.escape(sec)}(.*?)## {re.escape(nxt)}", body, re.DOTALL)
            if chunk and re.search(r"\bS\d+\b", chunk.group(1)):
                cited_sections += 1
        cited = set(re.findall(r"\b(S\d+)\b", body))
        unknown = cited - known
        self.score = 0.0 if unknown else cited_sections / len(FACTUAL)
        self.reason = f"{cited_sections}/{len(FACTUAL)} factual sections cited; unknown ids: {sorted(unknown) or 'none'}"
        self.success = self.score >= self.threshold
        return self.score

    @property
    def __name__(self):
        return "Citation integrity"


class NoPersonalData(_Deterministic):
    """No bank details and no policyholder name in the note (procedure §7, minimisation)."""

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        names = (test_case.additional_metadata or {}).get("forbidden_strings", [])
        leaks = [n for n in names if n and n.lower() in test_case.actual_output.lower()]
        if IBAN.search(test_case.actual_output):
            leaks.append("IBAN pattern")
        self.score = 0.0 if leaks else 1.0
        self.reason = f"leaks: {leaks or 'none'}"
        self.success = self.score >= self.threshold
        return self.score

    @property
    def __name__(self):
        return "No personal data"
