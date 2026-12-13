"""Draft the golden set: scan claims, label them with the independent oracle, stratify, write YAML.

    python -m claimpilot_evals.build_golden --scan 1200 --per-category 4 --out golden/golden-set.yaml

The output is a DRAFT. In a real engagement, senior handlers review every label (field `reviewed`);
the lab asks you to review a sample and record disagreements.
"""
from __future__ import annotations

import argparse
import asyncio
import os
from collections import defaultdict
from pathlib import Path

import yaml

from .oracle import Sources, label, to_dict

MUST_INCLUDE = ["SIN-00000042"]


async def build(scan: int, per_category: int) -> list[dict]:
    src = Sources(os.getenv("LEGACY_BASE_URL", "http://localhost:8000"), os.getenv("LEGACY_API_TOKEN", "dev-legacy-token"),
                  os.getenv("WAREHOUSE_MCP_URL", "http://localhost:5000/mcp"))
    ids = [f"SIN-{i:08d}" for i in range(1, scan + 1)]
    scores = await src.fraud_scores(ids)
    by_cat: dict[str, list] = defaultdict(list)
    for cid in ids:
        s, p, g = src.raw(cid)
        lbl = label(s, p, g, scores[cid])
        by_cat[(lbl.category, lbl.expected_next_step)].append(lbl)
    chosen = []
    for key in sorted(by_cat):
        cap = 10 if key[0] in {"terminated", "fraud", "fraud_terminated"} else (99 if key[0] == "planted" else per_category)
        chosen += by_cat[key][:cap]
    ids_chosen = {c.claim_id for c in chosen}
    for cid in MUST_INCLUDE:
        if cid not in ids_chosen:
            s, p, g = src.raw(cid)
            chosen.append(label(s, p, g, (await src.fraud_scores([cid]))[cid]))
    return [dict(to_dict(c), reviewed=False) for c in sorted(chosen, key=lambda x: x.claim_id)]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scan", type=int, default=1200)
    ap.add_argument("--per-category", type=int, default=4)
    ap.add_argument("--out", type=Path, default=Path("golden/golden-set.yaml"))
    a = ap.parse_args()
    cases = asyncio.run(build(a.scan, a.per_category))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    header = ("# ClaimPilot golden set (synthetic data). Labels drafted by the independent oracle\n"
              "# (src/claimpilot_evals/oracle.py) from procedure PRO-SIN-AUTO-004; `reviewed` is set by a human.\n")
    a.out.write_text(header + yaml.safe_dump({"version": 1, "procedure": "PRO-SIN-AUTO-004 v3.2", "cases": cases},
                                             sort_keys=False, allow_unicode=True), encoding="utf-8")
    cats = defaultdict(int)
    for c in cases:
        cats[c["expected_next_step"]] += 1
    print(f"{len(cases)} cases -> {a.out}  {dict(cats)}")


if __name__ == "__main__":
    main()
