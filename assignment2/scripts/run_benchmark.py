#!/usr/bin/env python
"""
Run the L665 literature-graph benchmark on three systems that share one model (qwen3.8-27b on IU
REALLMS, temperature 0) and differ only in what they are given:

  closed_book   the question alone
  graph_spacy   triples retrieved from the 363-paper spaCy graph (spacy_triples_n378.jsonl)
  graph_llm     triples retrieved from the 363-paper LLM graph   (llm_triples_n378.jsonl)

Lives in assignment2/scripts/ (next to run_qa_eval.py) with paper_metadata.csv, and uses common.py
(load_triples) and llm_extract.py (model, REALLMS URL, API key) from there. The benchmark file is
final_project/benchmark/benchmark_v2.json in the same repository (the default).

What differs from run_qa_eval.py (the exam run):
- Papers. Each triple is shown with its paper ("[Kuschmann & Lowit 2021: <title>]"), and a
  question that names papers ("In Kuschmann and Lowit's study ...") retrieves triples from those
  papers only: up to --per-paper triples each, ranked by word overlap with the question. Papers are
  found by the first author's surname (case-sensitive) and, if the question gives a year, the year
  (+-1). Questions that name no paper retrieve from the whole graph (--limit triples), as before.
- Abstention. Every system replies NOT_IN_CORPUS when it cannot answer. That is correct for the
  six not-in-corpus questions and wrong (counted as abstained) for the others.
- Answers. Lists are answered in full (items separated by ";"); graph systems also name the
  triples they used ("Triples: 3, 7").
- Scoring. A judge call (same model, temperature 0) compares each answer with the gold answer and
  its evidence: correct / partial / wrong, and for list questions the gold items found and the
  extra items, from which set F1 is computed. Not-in-corpus questions are scored without a judge.
  --no-judge skips the judge; the CSV has an empty human_verdict column for a manual check.
- Evidence (graph systems, no model call). For each question: is there a triple anywhere in the
  graph that was extracted from a gold evidence sentence (gold_in_graph), was one retrieved
  (gold_retrieved), and did the answer cite one (gold_cited)? This locates where an error enters:
  extraction, retrieval or answering (report, Section 3.2).

Usage (from assignment2/scripts/, with REALLMS_API_KEY set as for run_qa_eval.py):
  python run_benchmark.py --dry-run          # no model calls: the papers each question names and
                                             # whether the gold evidence is in the graph
  python run_benchmark.py --ids Q01 E17 E18 --out-prefix bench_test   # a quick test
  python run_benchmark.py                    # the full run (all systems, all questions)
Results go to ../evaluation/<out-prefix>.jsonl (one line per question x system, appended as it
runs, so an interrupted run resumes where it stopped), <out-prefix>.csv, and
<out-prefix>_summary.md / .json (per question type and per strength).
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

from common import ROOT, load_triples  # noqa: E402  (Victor's assignment2/scripts/common.py)

SYSTEMS = ["closed_book", "graph_spacy", "graph_llm"]
ABSTAIN = "NOT_IN_CORPUS"
THINK = re.compile(r"<think>.*?</think>", re.IGNORECASE | re.DOTALL)  # as in llm_extract.py
# Words ignored when matching a question to triples: run_qa_eval.py's list plus question words
# ("how", "many", "study", "according" ...) that match nearly every triple.
STOP = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "which", "what", "who",
    "that", "is", "are", "was", "were", "has", "have", "after", "from", "most", "likely", "type",
    "types", "dysarthria", "speech", "patient", "associated", "among", "should", "not", "be",
    "performed", "this", "than", "did", "does", "do", "how", "many", "their", "its", "study",
    "paper", "papers", "corpus", "according", "al", "et", "use", "used", "using", "each", "both",
}

# Question type -> (kind, strength). Lists are split by the number of evidence papers.
STRENGTH = {
    "single_fact": "grounding", "list_one_paper": "grounding", "qualifier": "grounding",
    "numbers": "grounding", "multi_hop": "connecting", "list_across_papers": "connecting",
    "not_in_corpus": "gaps",
}


def tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) > 2 and w not in STOP}


def kind(q: dict) -> str:
    t = q["type"]
    if t == "list":
        return "list_across_papers" if len({e["doc"] for e in q.get("evidence", [])}) > 1 else "list_one_paper"
    return "numbers" if t == "out_of_schema" else t


def answer_text(q: dict) -> str:
    a = q["answer"]
    return "; ".join(a) if isinstance(a, list) else str(a)


# ---------------------------------------------------------------- papers

def load_papers(path: Path) -> dict[str, dict]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    papers = {}
    for r in rows:
        surnames = [s for s in r["surnames"].split("; ") if s]
        papers[r["doc_id"]] = {"label": r["label"], "title": r["title"], "first": surnames[0] if surnames else "",
                               "n_authors": len(surnames), "year": int(r["year"]) if r["year"].isdigit() else None}
    return papers


def named_papers(question: str, papers: dict[str, dict]) -> list[str]:
    """Papers whose first author's surname occurs in the question (case-sensitive, whole word). A
    surname followed by "et al." matches only papers with more than one author (so "Korzekwa et al."
    is the 2019 paper, not Korzekwa's 2022 thesis). If the question gives years, only papers within
    one year of one of them."""
    hits = []
    for doc, p in papers.items():
        if not p["first"]:
            continue
        m = re.search(r"(?<!\w)" + re.escape(p["first"]) + r"(?!\w)(\s+et\s+al)?", question)
        if m and not (m.group(1) and p["n_authors"] < 2):
            hits.append(doc)
    years = [int(y) for y in re.findall(r"\b(?:19|20)\d\d\b", question)]
    if years and hits:
        dated = [d for d in hits if papers[d]["year"] and any(abs(papers[d]["year"] - y) <= 1 for y in years)]
        hits = dated or hits
    return hits


# ---------------------------------------------------------------- retrieval

def triple_text(row: dict) -> str:
    return " ".join(str(row.get(k, "")) for k in
                    ("subject", "predicate", "object", "subject_type", "object_type", "evidence"))


def retrieve(triples: list[dict], question: str, docs: list[str], per_paper: int, limit: int) -> list[dict]:
    q = tokens(question)
    def ranked(rows):
        scored = [(len(q & tokens(triple_text(r))), r) for r in rows]
        scored.sort(key=lambda x: (-x[0], x[1].get("subject", ""), x[1].get("object", "")))
        return scored
    if docs:  # the question names papers: their triples only, best first, including weak matches
        out = []
        for d in docs:
            out += [r for _, r in ranked([r for r in triples if r.get("doc_id") == d])[:per_paper]]
        return out
    return [r for s, r in ranked(triples) if s > 0][:limit]


def format_context(rows: list[dict], papers: dict[str, dict]) -> str:
    if not rows:
        return "NO_MATCHING_TRIPLES"
    lines = []
    for i, r in enumerate(rows, 1):
        p = papers.get(r.get("doc_id"), {"label": r.get("doc_id", "?"), "title": ""})
        ev = (r.get("evidence") or "").replace("\n", " ")
        lines.append(
            f"{i}. [{p['label']}: {p['title']}]\n"
            f"   ({r.get('subject_type')}) {r.get('subject')} --{r.get('predicate')}--> "
            f"({r.get('object_type')}) {r.get('object')}; polarity={r.get('polarity') or 'positive'}; "
            f"modality={r.get('modality') or 'none'}\n"
            f"   evidence: \"{ev[:300]}\"")
    return "\n".join(lines)


# ---------------------------------------------------------------- evidence checks (no model)

def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def from_gold(row: dict, evidence: list[dict]) -> bool:
    """Was this triple extracted from one of the gold evidence sentences?"""
    ev = norm(row.get("evidence"))
    if not ev:
        return False
    for e in evidence:
        if row.get("doc_id") != e["doc"]:
            continue
        quote = norm(e["quote"])
        if quote in ev or ev in quote:
            return True
        qt, et = tokens(quote), tokens(ev)
        if qt and et and len(qt & et) >= 0.6 * min(len(qt), len(et)):
            return True
    return False


# ---------------------------------------------------------------- model calls

def prompt_for(system: str, question: str, context: str | None) -> str:
    rules = ("Give the answer only, as briefly as possible but complete: if the question asks for several "
             "items, list all of them separated by semicolons; if it asks for several values, give each.")
    if system == "closed_book":
        return ("You answer questions about the research literature on dysarthria, from your own knowledge. "
                f"{rules} If you do not know the answer, or you believe no paper reports it, reply exactly "
                f"{ABSTAIN}.\n\nQuestion: {question}")
    return ("You answer questions about a collection of research papers on dysarthria using ONLY the "
            "knowledge-graph triples below. Each triple shows the paper it was extracted from and the "
            "sentence it came from. Do not use outside knowledge. If the triples do not support an "
            f"answer, reply exactly {ABSTAIN}. Otherwise: {rules} Then, on a new line, write 'Triples:' "
            "and the numbers of the triples you used.\n\n"
            f"Triples:\n{context}\n\nQuestion: {question}")


JUDGE = """You grade an answer to a question about research papers against the gold answer.

Question: {question}
Question type: {qtype}
Gold answer: {gold}
Gold evidence from the papers: {evidence}
Answer to grade: {pred}

Rules: The answer is "correct" if it gives the gold answer's content (wording may differ; extra
correct detail is fine), "partial" if it gives only part of it or adds a wrong claim, "wrong"
otherwise. For yes/no questions the yes or no must match. For list questions, also count the gold
items (gold_items), how many of them the answer gives (matched_items), and how many items the answer
gives that are not in the gold answer (extra_items); for other questions set these to 0.
Reply with JSON only: {{"verdict": "correct|partial|wrong", "gold_items": 0, "matched_items": 0,
"extra_items": 0, "reason": "one sentence"}}"""


def call(client, model: str, prompt: str) -> str:
    resp = client.chat.completions.create(model=model, temperature=0,
                                          messages=[{"role": "user", "content": prompt}])
    return THINK.sub("", resp.choices[0].message.content or "").strip()


def parse_answer(raw: str) -> tuple[str, list[int]]:
    m = re.search(r"^\s*Triples\s*:\s*(.*)$", raw, flags=re.I | re.M)
    cited = [int(n) for n in re.findall(r"\d+", m.group(1))] if m else []
    answer = (raw[:m.start()] if m else raw).strip()
    answer = re.sub(r"^answer\s*:\s*", "", answer, flags=re.I).strip()
    return answer, cited


def is_abstain(answer: str) -> bool:
    return answer.strip().strip("`\"'. ").upper().startswith(ABSTAIN)


def judge(client, model: str, q: dict, answer: str) -> dict:
    ev = " | ".join(e["quote"] for e in q.get("evidence", [])) or "(none)"
    raw = call(client, model, JUDGE.format(question=q["question"], qtype=q["type"], gold=answer_text(q),
                                           evidence=ev, pred=answer))
    m = re.search(r"\{.*\}", raw, flags=re.S)
    try:
        out = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        out = {}
    if out.get("verdict") not in {"correct", "partial", "wrong"}:
        return {"verdict": "unparsed", "reason": raw[:300]}
    return out


def list_f1(j: dict) -> float | None:
    g, m, x = (int(j.get(k) or 0) for k in ("gold_items", "matched_items", "extra_items"))
    if g <= 0:
        return None
    p = m / (m + x) if m + x else 0.0
    r = min(m, g) / g
    return round(2 * p * r / (p + r), 3) if p + r else 0.0


# ---------------------------------------------------------------- summary

def summarize(rows: list[dict], systems: list[str]) -> tuple[str, list[dict]]:
    order = ["single_fact", "list_one_paper", "qualifier", "numbers", "multi_hop", "list_across_papers",
             "not_in_corpus"]
    table, md = [], []
    md.append("| System | Group | n | Correct | Partial | Abstained | List F1 | Gold in graph | Retrieved | Cited |")
    md.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for s in systems:
        sub = [r for r in rows if r["system"] == s]
        groups = [(k, [r for r in sub if r["kind"] == k]) for k in order]
        groups += [(f"strength: {st}", [r for r in sub if STRENGTH[r["kind"]] == st])
                   for st in ("grounding", "connecting", "gaps")]
        groups.append(("all", sub))
        for name, g in groups:
            if not g:
                continue
            f1 = [r["list_f1"] for r in g if r["list_f1"] not in (None, "")]
            graph = s != "closed_book"
            rec = {"system": s, "group": name, "n": len(g),
                   "correct": sum(r["verdict"] == "correct" for r in g),
                   "partial": sum(r["verdict"] == "partial" for r in g),
                   "abstained": sum(bool(r["abstained"]) for r in g),
                   "list_f1": round(sum(f1) / len(f1), 3) if f1 else None,
                   "gold_in_graph": sum(bool(r["gold_in_graph"]) for r in g) if graph else None,
                   "gold_retrieved": sum(bool(r["gold_retrieved"]) for r in g) if graph else None,
                   "gold_cited": sum(bool(r["gold_cited"]) for r in g) if graph else None}
            table.append(rec)
            cell = lambda v: "—" if v is None else str(v)  # noqa: E731
            md.append(f"| {s} | {name} | {rec['n']} | {rec['correct']} | {rec['partial']} | {rec['abstained']} | "
                      f"{cell(rec['list_f1'])} | {cell(rec['gold_in_graph'])} | {cell(rec['gold_retrieved'])} | "
                      f"{cell(rec['gold_cited'])} |")
    note = ("\nCorrect and Partial come from the judge (blank verdicts if run with --no-judge). Gold in graph / "
            "Retrieved / Cited count questions with a triple extracted from a gold evidence sentence anywhere in "
            "the graph / among the retrieved triples / among the triples the answer cited (not-in-corpus "
            "questions have no evidence, so they count 0).\n")
    return "\n".join(md) + "\n" + note, table


# ---------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--benchmark", type=Path,
                    default=ROOT.parent / "final_project" / "benchmark" / "benchmark_v2.json",
                    help="benchmark JSON (default: final_project/benchmark/benchmark_v2.json)")
    ap.add_argument("--papers", type=Path, default=HERE / "paper_metadata.csv")
    ap.add_argument("--systems", nargs="+", choices=SYSTEMS, default=SYSTEMS)
    ap.add_argument("--ids", nargs="+", help="only these question ids")
    ap.add_argument("--tag", default="n378", help="graph files: <extractor>_triples_<tag>.jsonl")
    ap.add_argument("--per-paper", type=int, default=12, help="triples per named paper")
    ap.add_argument("--limit", type=int, default=20, help="triples when the question names no paper")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="no model calls")
    ap.add_argument("--out-prefix", default="benchmark_results")
    args = ap.parse_args()

    questions = json.loads(args.benchmark.read_text(encoding="utf-8"))
    if args.ids:
        questions = [q for q in questions if q["id"] in set(args.ids)]
    papers = load_papers(args.papers)
    graphs = {}
    for s in args.systems:
        if s.startswith("graph_"):
            graphs[s] = load_triples(s.split("_", 1)[1], args.tag)
            if not graphs[s]:
                raise SystemExit(f"no triples for {s} ({s.split('_', 1)[1]}_triples_{args.tag}.jsonl)")
            print(f"loaded {s}: {len(graphs[s])} triples", flush=True)

    if args.dry_run:
        for q in questions:
            docs = named_papers(q["question"], papers)
            print(f"== {q['id']} [{kind(q)}] names: {', '.join(papers[d]['label'] for d in docs) or '(none)'}")
            gold_docs = {e['doc'] for e in q.get("evidence", [])}
            if docs and not gold_docs <= set(docs):
                print(f"   NOTE: gold evidence papers not all named: {sorted(gold_docs - set(docs))}")
            for s, triples in graphs.items():
                hits = retrieve(triples, q["question"], docs, args.per_paper, args.limit)
                ev = q.get("evidence", [])
                print(f"   {s}: retrieved {len(hits)}; gold in graph {any(from_gold(r, ev) for r in triples)}; "
                      f"gold retrieved {any(from_gold(r, ev) for r in hits)}")
        return

    from llm_extract import MODEL_ID, REALLMS_BASE_URL, load_api_key  # Victor's REALLMS settings
    from openai import OpenAI
    client = OpenAI(api_key=load_api_key(), base_url=REALLMS_BASE_URL)

    out_dir = ROOT / "evaluation"
    log = out_dir / f"{args.out_prefix}.jsonl"
    done = set()
    if log.exists():
        done = {(r["id"], r["system"]) for r in map(json.loads, log.read_text(encoding="utf-8").splitlines()) if r}
    with log.open("a", encoding="utf-8") as fh:
        for q in questions:
            docs = named_papers(q["question"], papers)
            ev = q.get("evidence", [])
            for s in args.systems:
                if (q["id"], s) in done:
                    continue
                hits, context = [], None
                if s != "closed_book":
                    hits = retrieve(graphs[s], q["question"], docs, args.per_paper, args.limit)
                    context = format_context(hits, papers)
                try:
                    raw = call(client, MODEL_ID, prompt_for(s, q["question"], context))
                except Exception as exc:  # noqa: BLE001
                    print(f"  {q['id']} {s}: ERROR {exc}; will retry on the next run", flush=True)
                    continue
                answer, cited = parse_answer(raw)
                abstained = is_abstain(answer)
                if kind(q) == "not_in_corpus":
                    j = {"verdict": "correct" if abstained else "wrong", "reason": "not-in-corpus rule"}
                elif abstained:
                    j = {"verdict": "wrong", "reason": "abstained"}
                elif args.no_judge:
                    j = {"verdict": "", "reason": ""}
                else:
                    j = judge(client, MODEL_ID, q, answer)
                cited_rows = [hits[i - 1] for i in cited if 0 < i <= len(hits)]
                rec = {"id": q["id"], "type": q["type"], "kind": kind(q), "system": s, "question": q["question"],
                       "gold": answer_text(q), "answer": answer, "abstained": int(abstained),
                       "verdict": j.get("verdict", ""), "list_f1": list_f1(j) if q["type"] == "list" else None,
                       "judge_reason": j.get("reason", ""), "named_papers": "; ".join(papers[d]["label"] for d in docs),
                       "retrieved": len(hits), "cited": " ".join(map(str, cited)),
                       "gold_in_graph": int(any(from_gold(r, ev) for r in graphs[s])) if s in graphs else "",
                       "gold_retrieved": int(any(from_gold(r, ev) for r in hits)) if s in graphs else "",
                       "gold_cited": int(any(from_gold(r, ev) for r in cited_rows)) if s in graphs else "",
                       "human_verdict": ""}
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
                print(f"  {q['id']} {s}: {answer[:90]!r} -> {rec['verdict'] or '-'}", flush=True)
                time.sleep(0.4)

    rows = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]
    with (out_dir / f"{args.out_prefix}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    md, table = summarize(rows, [s for s in SYSTEMS if any(r["system"] == s for r in rows)])
    (out_dir / f"{args.out_prefix}_summary.md").write_text(md, encoding="utf-8")
    (out_dir / f"{args.out_prefix}_summary.json").write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
