#!/usr/bin/env python
"""Open-book text RAG for the final project (Damir Phase 11 style).

Builds a passage index over corpus texts and answers the literature benchmark
(and optionally the Quizlet exams) with the same frozen REALLMS model used
elsewhere. Two retrieval pools:

  text_rag_holdout  the 15 rag_holdout papers (never put in the KGs)
  text_rag_graph    the 363 graph-split papers (fair text vs graph on the
                    literature benchmark, whose gold comes from those papers)

Retrieval is word-overlap ranking over character chunks (same spirit as the
triple retriever; no extra embedding dependency). Answers abstain with
NOT_IN_CORPUS when passages do not support an answer. Judging reuses the
benchmark judge prompt for literature questions; exams use the same soft match
as run_qa_eval.py.

Usage (from assignment2/scripts/, REALLMS_API_KEY set):
  python run_text_rag.py --dry-run
  python run_text_rag.py --benchmark-only
  python run_text_rag.py --exams-only
  python run_text_rag.py
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import ROOT, SOURCES_EXPAND, TEXT_DIR_EXPAND, load_sources  # noqa: E402
from llm_extract import MODEL_ID, REALLMS_BASE_URL, THINK, load_api_key  # noqa: E402
from run_benchmark import (  # noqa: E402
    ABSTAIN,
    STRENGTH,
    answer_text,
    is_abstain,
    judge,
    kind,
    list_f1,
    load_papers,
    named_papers,
    tokens,
)
from run_qa_eval import score_match  # noqa: E402

CHUNK_CHARS = 1200
CHUNK_OVERLAP = 200
TOP_K = 8
SYSTEMS = ["text_rag_holdout", "text_rag_graph"]


def normalize(text: str) -> str:
    text = THINK.sub("", text or "").strip()
    text = re.sub(r"^answer\s*:\s*", "", text, flags=re.I).strip()
    return re.sub(r"\s+", " ", text).strip("`\"' ")


def chunk_text(doc_id: str, text: str) -> list[dict]:
    text = text.strip()
    if not text:
        return []
    chunks = []
    start = 0
    n = len(text)
    idx = 0
    while start < n:
        end = min(n, start + CHUNK_CHARS)
        if end < n:
            # prefer break at paragraph/sentence
            window = text[start:end]
            br = max(window.rfind("\n\n"), window.rfind(". "), window.rfind("\n"))
            if br > CHUNK_CHARS // 3:
                end = start + br + 1
        piece = text[start:end].strip()
        if piece:
            idx += 1
            chunks.append({"doc_id": doc_id, "chunk_id": f"{doc_id}#{idx}", "text": piece, "start": start})
        if end >= n:
            break
        start = max(end - CHUNK_OVERLAP, start + 1)
    return chunks


def build_index(doc_ids: list[str], text_dir: Path) -> list[dict]:
    chunks: list[dict] = []
    for doc_id in doc_ids:
        path = text_dir / f"{doc_id}.txt"
        if not path.exists():
            raise SystemExit(f"missing text: {path}")
        chunks.extend(chunk_text(doc_id, path.read_text(encoding="utf-8")))
    return chunks


def retrieve(chunks: list[dict], question: str, prefer_docs: list[str] | None, limit: int = TOP_K) -> list[dict]:
    q = tokens(question)
    pool = chunks
    if prefer_docs:
        focused = [c for c in chunks if c["doc_id"] in prefer_docs]
        if focused:
            pool = focused
    scored = []
    for c in pool:
        overlap = len(q & tokens(c["text"]))
        if overlap:
            scored.append((overlap, c))
    scored.sort(key=lambda x: (-x[0], x[1]["doc_id"], x[1]["start"]))
    return [c for _, c in scored[:limit]]


def format_passages(rows: list[dict], papers: dict[str, dict]) -> str:
    if not rows:
        return "NO_MATCHING_PASSAGES"
    lines = []
    for i, c in enumerate(rows, 1):
        p = papers.get(c["doc_id"], {"label": c["doc_id"], "title": ""})
        excerpt = c["text"].replace("\n", " ")
        lines.append(f"{i}. [{p['label']}: {p['title']}]\n   {excerpt[:900]}")
    return "\n".join(lines)


def ask_rag(client, question: str, context: str) -> str:
    prompt = (
        "You answer questions about a collection of research papers on dysarthria using ONLY the "
        "retrieved passages below. Do not use outside knowledge. If the passages do not support an "
        f"answer, reply exactly {ABSTAIN}. Otherwise give a brief complete answer. If the question "
        "asks for several items, list them separated by semicolons. Then on a new line write "
        "'Passages:' and the numbers of the passages you used.\n\n"
        f"Passages:\n{context}\n\nQuestion: {question}"
    )
    resp = client.chat.completions.create(
        model=MODEL_ID,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )
    return normalize(resp.choices[0].message.content or "")


def parse_answer(raw: str) -> tuple[str, list[int]]:
    m = re.search(r"^\s*Passages\s*:\s*(.*)$", raw, flags=re.I | re.M)
    cited = [int(n) for n in re.findall(r"\d+", m.group(1))] if m else []
    answer = (raw[: m.start()] if m else raw).strip()
    answer = re.sub(r"^answer\s*:\s*", "", answer, flags=re.I).strip()
    return answer, cited


def gold_in_passages(passages: list[dict], evidence: list[dict]) -> tuple[bool, bool]:
    """Return (gold_doc_retrieved, gold_quote_overlap)."""
    if not evidence:
        return False, False
    docs = {e["doc"] for e in evidence}
    got_doc = any(c["doc_id"] in docs for c in passages)
    quote_hit = False
    for e in evidence:
        q = re.sub(r"\s+", " ", e.get("quote", "").lower())
        qt = tokens(e.get("quote", ""))
        for c in passages:
            if c["doc_id"] != e["doc"]:
                continue
            blob = re.sub(r"\s+", " ", c["text"].lower())
            if q and (q[:120] in blob or blob[:120] in q):
                quote_hit = True
                break
            ct = tokens(c["text"])
            if qt and ct and len(qt & ct) >= 0.5 * min(len(qt), len(ct)):
                quote_hit = True
                break
        if quote_hit:
            break
    return got_doc, quote_hit


def summarize_bench(rows: list[dict], systems: list[str]) -> str:
    order = [
        "single_fact", "list_one_paper", "qualifier", "numbers", "multi_hop",
        "list_across_papers", "not_in_corpus",
    ]
    lines = [
        "| System | Group | n | Correct | Partial | Abstained | Gold doc hit | Quote hit |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for s in systems:
        sub = [r for r in rows if r["system"] == s]
        groups = [(k, [r for r in sub if r["kind"] == k]) for k in order]
        groups += [(f"strength: {st}", [r for r in sub if STRENGTH[r["kind"]] == st])
                   for st in ("grounding", "connecting", "gaps")]
        groups.append(("all", sub))
        for name, g in groups:
            if not g:
                continue
            lines.append(
                f"| {s} | {name} | {len(g)} | "
                f"{sum(r['verdict']=='correct' for r in g)} | "
                f"{sum(r['verdict']=='partial' for r in g)} | "
                f"{sum(bool(r['abstained']) for r in g)} | "
                f"{sum(bool(r['gold_doc_hit']) for r in g)} | "
                f"{sum(bool(r['gold_quote_hit']) for r in g)} |"
            )
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sources", type=Path, default=SOURCES_EXPAND)
    ap.add_argument("--text-dir", type=Path, default=TEXT_DIR_EXPAND)
    ap.add_argument("--papers", type=Path, default=HERE / "paper_metadata.csv")
    ap.add_argument("--benchmark", type=Path,
                    default=ROOT.parent / "final_project" / "benchmark" / "benchmark.json")
    ap.add_argument("--exams", type=Path, default=ROOT / "evaluation" / "external_questions.csv")
    ap.add_argument("--systems", nargs="+", choices=SYSTEMS, default=SYSTEMS)
    ap.add_argument("--benchmark-only", action="store_true")
    ap.add_argument("--exams-only", action="store_true")
    ap.add_argument("--ids", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out-prefix", default="text_rag_results")
    args = ap.parse_args()

    sources = load_sources(args.sources)
    holdout_ids = [r["doc_id"] for r in sources if r.get("split") == "rag_holdout"]
    graph_ids = [r["doc_id"] for r in sources if r.get("split", "graph") == "graph"]
    papers = load_papers(args.papers)

    indexes = {}
    if "text_rag_holdout" in args.systems:
        indexes["text_rag_holdout"] = build_index(holdout_ids, args.text_dir)
        print(f"holdout index: {len(holdout_ids)} docs, {len(indexes['text_rag_holdout'])} chunks", flush=True)
    if "text_rag_graph" in args.systems:
        indexes["text_rag_graph"] = build_index(graph_ids, args.text_dir)
        print(f"graph-doc index: {len(graph_ids)} docs, {len(indexes['text_rag_graph'])} chunks", flush=True)

    do_bench = not args.exams_only
    do_exams = not args.benchmark_only
    if args.dry_run:
        if do_bench:
            questions = json.loads(args.benchmark.read_text(encoding="utf-8"))
            if args.ids:
                questions = [q for q in questions if q["id"] in set(args.ids)]
            for q in questions[:5]:
                docs = named_papers(q["question"], papers)
                print(f"== {q['id']} names: {docs or '(none)'}")
                for s, chunks in indexes.items():
                    hits = retrieve(chunks, q["question"], docs or None)
                    doc_hit, quote_hit = gold_in_passages(hits, q.get("evidence", []))
                    print(f"   {s}: {len(hits)} passages; gold_doc={doc_hit} quote={quote_hit}")
        print("dry-run done")
        return

    from openai import OpenAI

    client = OpenAI(api_key=load_api_key(), base_url=REALLMS_BASE_URL)
    out_dir = ROOT / "evaluation"
    log = out_dir / f"{args.out_prefix}.jsonl"
    done = set()
    if log.exists():
        done = {(r["id"], r["system"], r.get("eval_set", "benchmark"))
                for r in map(json.loads, log.read_text(encoding="utf-8").splitlines()) if r}

    def append(rec: dict) -> None:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # ---- literature benchmark ----
    if do_bench:
        questions = json.loads(args.benchmark.read_text(encoding="utf-8"))
        if args.ids:
            questions = [q for q in questions if q["id"] in set(args.ids)]
        for q in questions:
            docs = named_papers(q["question"], papers)
            ev = q.get("evidence", [])
            for s in args.systems:
                key = (q["id"], s, "benchmark")
                if key in done:
                    continue
                hits = retrieve(indexes[s], q["question"], docs or None)
                context = format_passages(hits, papers)
                try:
                    raw = ask_rag(client, q["question"], context)
                except Exception as exc:  # noqa: BLE001
                    print(f"  {q['id']} {s}: ERROR {exc}", flush=True)
                    continue
                answer, cited = parse_answer(raw)
                abstained = is_abstain(answer)
                if kind(q) == "not_in_corpus":
                    j = {"verdict": "correct" if abstained else "wrong", "reason": "not-in-corpus rule"}
                elif abstained:
                    j = {"verdict": "wrong", "reason": "abstained"}
                else:
                    j = judge(client, MODEL_ID, q, answer)
                doc_hit, quote_hit = gold_in_passages(hits, ev)
                rec = {
                    "eval_set": "benchmark",
                    "id": q["id"],
                    "type": q["type"],
                    "kind": kind(q),
                    "system": s,
                    "question": q["question"],
                    "gold": answer_text(q),
                    "answer": answer,
                    "abstained": int(abstained),
                    "verdict": j.get("verdict", ""),
                    "list_f1": list_f1(j) if q["type"] == "list" else None,
                    "judge_reason": j.get("reason", ""),
                    "named_papers": "; ".join(papers[d]["label"] for d in docs),
                    "retrieved": len(hits),
                    "cited": " ".join(map(str, cited)),
                    "gold_doc_hit": int(doc_hit),
                    "gold_quote_hit": int(quote_hit),
                }
                append(rec)
                print(f"  [bench] {q['id']} {s}: {answer[:80]!r} -> {rec['verdict']}", flush=True)
                time.sleep(0.35)

    # ---- external exams ----
    if do_exams:
        with args.exams.open(newline="", encoding="utf-8") as fh:
            exams = [r for r in csv.DictReader(fh) if r.get("key_type") == "published_key"]
        if args.ids:
            exams = [r for r in exams if r["id"] in set(args.ids)]
        for row in exams:
            qid, question, gold = row["id"], row["question"], row["answer"]
            for s in args.systems:
                key = (qid, s, "exam")
                if key in done:
                    continue
                hits = retrieve(indexes[s], question, None)
                context = format_passages(hits, papers)
                try:
                    raw = ask_rag(client, question, context)
                except Exception as exc:  # noqa: BLE001
                    print(f"  {qid} {s}: ERROR {exc}", flush=True)
                    continue
                answer, cited = parse_answer(raw)
                abstained = is_abstain(answer)
                exam_ok = (not abstained) and score_match(answer, gold)
                rec = {
                    "eval_set": "exam",
                    "id": qid,
                    "type": "exam",
                    "kind": "exam",
                    "system": s,
                    "question": question,
                    "gold": gold,
                    "answer": answer,
                    "abstained": int(abstained),
                    "verdict": "correct" if exam_ok else ("wrong" if not abstained else "wrong"),
                    "exam_correct": int(exam_ok),
                    "list_f1": None,
                    "judge_reason": "exam soft-match" if exam_ok else ("abstained" if abstained else "no match"),
                    "named_papers": "",
                    "retrieved": len(hits),
                    "cited": " ".join(map(str, cited)),
                    "gold_doc_hit": "",
                    "gold_quote_hit": "",
                }
                append(rec)
                print(f"  [exam] {qid} {s}: {answer[:80]!r} -> exam={exam_ok}", flush=True)
                time.sleep(0.35)

    rows = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]
    fieldnames: list[str] = []
    for r in rows:
        for k in r:
            if k not in fieldnames:
                fieldnames.append(k)
    with (out_dir / f"{args.out_prefix}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    bench_rows = [r for r in rows if r.get("eval_set") == "benchmark"]
    exam_rows = [r for r in rows if r.get("eval_set") == "exam"]
    md = ["# Text RAG results", "", f"Model: `{MODEL_ID}`. Chunks ~{CHUNK_CHARS} chars, top-{TOP_K}.", ""]
    if bench_rows:
        md.append("## Literature benchmark")
        md.append("")
        md.append(summarize_bench(bench_rows, [s for s in SYSTEMS if any(r["system"] == s for r in bench_rows)]))
        md.append("")
    if exam_rows:
        md.append("## Quizlet / CETP exams")
        md.append("")
        md.append("| System | Correct | Abstained | n |")
        md.append("| --- | ---: | ---: | ---: |")
        for s in SYSTEMS:
            sub = [r for r in exam_rows if r["system"] == s]
            if not sub:
                continue
            md.append(
                f"| {s} | {sum(int(r.get('exam_correct') or 0) for r in sub)}/{len(sub)} | "
                f"{sum(bool(r['abstained']) for r in sub)} | {len(sub)} |"
            )
        md.append("")
    md.append(
        "Holdout RAG uses only the 15 `rag_holdout` papers (not in either KG). "
        "Graph-doc RAG uses the 363 graph-split papers — the fair open-book text arm for the "
        "literature benchmark."
    )
    (out_dir / f"{args.out_prefix}_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print("wrote", out_dir / f"{args.out_prefix}.csv")


if __name__ == "__main__":
    main()
