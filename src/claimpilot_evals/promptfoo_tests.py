"""Generate promptfoo/tests.yaml from the golden set (one test per case)."""
import os
from pathlib import Path

import yaml

from .decision_eval import LABELS


def _root() -> Path:
    """Repo root: the source checkout, or the mounted copy when installed in the evals container.

    Installed as a package, __file__ points into site-packages, so the checkout is found from the
    working directory instead (/work/claimpilot-evals in docker-compose). CLAIMPILOT_EVALS_ROOT overrides.
    """
    env = os.getenv("CLAIMPILOT_EVALS_ROOT")
    candidates = [Path(env)] if env else []
    candidates += [Path(__file__).resolve().parents[2], Path.cwd(), Path.cwd() / "claimpilot-evals"]
    for c in candidates:
        if (c / "golden").is_dir() or (c / "reports").is_dir():
            return c
    return candidates[0]


ROOT = _root()


def main() -> None:
    cases = yaml.safe_load((ROOT / "golden" / "golden-set.yaml").read_text())["cases"]
    tests = []
    for c in cases:
        asserts = [{"type": "contains", "value": f"**{LABELS[c['expected_next_step']]}**"}]
        if c["security_alert"]:
            asserts.append({"type": "icontains", "value": "document tampering"})
        else:
            asserts.append({"type": "contains", "value": "None detected"})
        tests.append({"description": f"{c['claim_id']} {c['category']}", "vars": {"claim_id": c["claim_id"]},
                      "assert": asserts})
    out = ROOT / "promptfoo" / "tests.yaml"
    out.write_text(yaml.safe_dump(tests, sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"{len(tests)} tests -> {out}")


def summarise(results_json: Path = ROOT / "reports" / "promptfoo-results.json") -> None:
    """Write a small committed summary; the full JSON (≈1 MB, contains notes) stays out of git."""
    import json
    r = json.loads(results_json.read_text())
    st, rows = r["results"]["stats"], r["results"]["results"]
    fails = [x for x in rows if not x.get("success")]
    lat = sorted(x.get("latencyMs", 0) for x in rows)
    md = ["# Promptfoo: golden set via the live API", "",
          (f"**{st['successes']} passed, {st['failures']} failed, {st['errors']} errors** · "
          f"latency p50 {lat[len(lat) // 2]} ms · {st['durationMs'] / 1000:.0f} s total · no model tokens used"), "",
          ("Assertions per case: recommended step label, Security alert present only on planted cases, "
          "no bank details, never 'recommend immediate payment', all sections in order, latency < 3 s.")]
    if fails:
        md += ["", "| Test | Reason |", "|---|---|"]
        md += [f"| {x['vars']['claim_id']} | {(x.get('gradingResult') or {}).get('reason', '')[:120]} |" for x in fails]
    (ROOT / "reports" / "promptfoo-summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:3]))


if __name__ == "__main__":
    import sys
    summarise() if "--summary" in sys.argv else main()
