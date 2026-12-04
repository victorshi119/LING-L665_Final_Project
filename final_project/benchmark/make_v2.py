#!/usr/bin/env python
"""
Freeze version 2 of the benchmark (benchmark_v2.json). Same as make_v1.py (kept unchanged, with
benchmark_v1.json), plus round 3: the nine expansion questions revised after the independent agent
review of the expansion set (expansion/review_by_agent_expansion.md;
expansion/apply_expansion_review_fixes.py), re-checked by Shintaro on 2026-12-04.

Sources:
- candidates.json: the 45 original questions (check_candidates.py; six papers, texts in texts/)
- expansion/expansion_candidates.json: the 24 expansion questions (check_expansion.py, rerun after
  the fixes; full corpus, texts in ner_assignment1/texts/)
- verification_results/{reviews, round2/reviews, round3/reviews}/<reviewer>/items/*.json

A question's verdict is its latest round's verdict; all must be Keep. The 8 reworded questions
must have a round-2 verdict and the 9 revised ones a round-3 verdict. Search hits are left out (see
the candidates files); every quote must have been found verbatim. Prints the file's SHA-256.
"""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The single human reviewer (Shintaro): the one folder under verification_results/reviews/
# (verification_results/ stays local; it is not in the repository).
REVIEWER = next(p.name for p in (HERE / "verification_results" / "reviews").iterdir() if p.is_dir())
RESULTS = HERE / "verification_results"
ROUNDS = [("round1", RESULTS / "reviews" / REVIEWER / "items"),
          ("round2", RESULTS / "round2" / "reviews" / REVIEWER / "items"),
          ("round3", RESULTS / "round3" / "reviews" / REVIEWER / "items")]
MUST = {"round2": {"L01", "L02", "L03", "L04", "L05", "L06", "L12", "M01"},
        "round3": {"E05", "E07", "E10", "E11", "E12", "E14", "E15", "E16", "E21"}}
KEEP_FIELDS = ["id", "type", "question", "answer", "evidence", "search_terms", "scope", "graph_relation",
               "how_found", "notes", "revision"]


def main() -> None:
    sets = [("original (six papers)", json.loads((HERE / "candidates.json").read_text(encoding="utf-8"))),
            ("expansion (full corpus)",
             json.loads((HERE / "expansion" / "expansion_candidates.json").read_text(encoding="utf-8")))]
    out = []
    for source, questions in sets:
        for q in questions:
            assert all(e.get("found_verbatim") for e in q.get("evidence", [])), q["id"]
            rounds = [(name, json.loads((d / f"{q['id']}.json").read_text()))
                      for name, d in ROUNDS if (d / f"{q['id']}.json").exists()]
            if not rounds:
                raise SystemExit(f"{q['id']}: no verdict in any round")
            latest = rounds[-1][1]["verdict"]
            if latest != "keep":
                raise SystemExit(f"{q['id']}: latest verdict is {latest!r}; apply it before freezing")
            for rnd, ids in MUST.items():
                if q["id"] in ids:
                    assert rounds[-1][0] == rnd, f"{q['id']}: changed question lacks a {rnd} verdict"
            item = {k: q[k] for k in KEEP_FIELDS if k in q and q[k] not in (None, "", [])}
            item["graph_relation"] = q.get("graph_relation")
            item["evidence"] = [{k: e[k] for k in ("doc", "line", "section", "quote") if e.get(k) is not None}
                                for e in q.get("evidence", [])]
            item["source"] = source
            item["verification"] = {"verdict": latest, "rounds": [name for name, _ in rounds],
                                    "reviewer": "Shintaro Sakai"}
            out.append(item)
    ids = [q["id"] for q in out]
    assert len(ids) == len(set(ids)), "duplicate ids"
    data = json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    (HERE / "benchmark_v2.json").write_text(data, encoding="utf-8")
    counts = {}
    for q in out:
        counts[q["type"]] = counts.get(q["type"], 0) + 1
    print(f"benchmark_v2.json: {len(out)} questions, {sum(len(q['evidence']) for q in out)} quotes; {counts}")
    print("sha256", hashlib.sha256(data.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
