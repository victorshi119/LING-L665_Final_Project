#!/usr/bin/env python
"""
Freeze the human-verified benchmark as version 1 (benchmark_v1.json).

Sources:
- candidates.json: the 45 questions of draft_questions.json with quote lines and sections
  (check_candidates.py; six papers, texts in texts/)
- expansion/expansion_candidates.json: the 24 expansion questions with quote lines
  (check_expansion.py; full corpus, texts in ner_assignment1/texts/)
- verification_results/reviews/<reviewer>/items/*.json: round 1 (2026-12-02, original 52 questions)
- verification_results/round2/reviews/<reviewer>/items/*.json: round 2 (2026-12-04, 8 reworded + 24 new)

A question's verdict is its latest round's verdict. Every question must have one, and only Keep
verdicts are allowed (stop otherwise). Search hits are left out (see the candidates files); every
quote must have been found verbatim. No paper text goes into the file beyond the short quotes.
Prints the file's SHA-256, which the README records as the frozen version.
"""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The single human reviewer (Shintaro): the one folder under verification_results/reviews/
# (verification_results/ stays local; it is not in the repository).
REVIEWER = next(p.name for p in (HERE / "verification_results" / "reviews").iterdir() if p.is_dir())
ROUNDS = [("round1", HERE / "verification_results" / "reviews" / REVIEWER / "items"),
          ("round2", HERE / "verification_results" / "round2" / "reviews" / REVIEWER / "items")]
KEEP_FIELDS = ["id", "type", "question", "answer", "evidence", "search_terms", "scope", "graph_relation",
               "how_found", "notes", "revision"]


def main() -> None:
    sets = [("original (six papers)", json.loads((HERE / "candidates.json").read_text(encoding="utf-8"))),
            ("expansion (full corpus)", json.loads((HERE / "expansion" / "expansion_candidates.json").read_text(encoding="utf-8")))]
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
            if q["id"] in {"L01", "L02", "L03", "L04", "L05", "L06", "L12", "M01"}:
                assert rounds[-1][0] == "round2", f"{q['id']}: reworded question lacks a round-2 verdict"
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
    target = HERE / "benchmark_v1.json"
    if target.exists() and target.read_text(encoding="utf-8") != data:
        # v1 is frozen; its inputs have changed since (nine expansion questions were revised for v2)
        raise SystemExit("benchmark_v1.json is frozen and differs from what the current inputs give; "
                         "not overwriting it. Use make_v2.py.")
    target.write_text(data, encoding="utf-8")
    counts = {}
    for q in out:
        counts[q["type"]] = counts.get(q["type"], 0) + 1
    print(f"benchmark_v1.json: {len(out)} questions, {sum(len(q['evidence']) for q in out)} quotes; {counts}")
    print("sha256", hashlib.sha256(data.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
