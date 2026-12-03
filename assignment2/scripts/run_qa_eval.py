"""Run external exam questions: closed-book text vs N=6 and N=378 graphs.

Compares the small A2 sample graphs against the expanded corpus graphs on the
same held-out Quizlet/CETP items so the presentation can show the result gap.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, load_triples
from llm_extract import MODEL_ID, REALLMS_BASE_URL, THINK, load_api_key
from openai import OpenAI

QUESTIONS = ROOT / "evaluation" / "external_questions.csv"
OUT_DIR = ROOT / "evaluation"
STOP = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "which",
    "what", "who", "that", "is", "are", "was", "were", "has", "have", "after",
    "from", "most", "likely", "type", "types", "dysarthria", "speech", "patient",
    "associated", "among", "should", "not", "be", "performed", "this", "than",
}


def tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if len(w) > 2 and w not in STOP}


def normalize(text: str) -> str:
    text = THINK.sub("", text or "").strip()
    text = re.sub(r"^answer\s*:\s*", "", text, flags=re.I).strip()
    text = text.strip("`\"' ")
    text = re.sub(r"\s+", " ", text)
    return text


def score_match(pred: str, gold: str) -> bool:
    p = normalize(pred).lower()
    g = normalize(gold).lower()
    if not p or p == "not_in_graph":
        return False
    if g in p or p in g:
        return True
    p_words = tokens(p)
    g_words = tokens(g)
    if not g_words:
        return False
    return g_words.issubset(p_words) or len(p_words & g_words) / len(g_words) >= 0.8


def retrieve(triples: list[dict], question: str, limit: int = 12) -> list[dict]:
    q = tokens(question)
    scored = []
    for row in triples:
        blob = " ".join(
            [
                row.get("subject", ""),
                row.get("predicate", ""),
                row.get("object", ""),
                row.get("subject_type", ""),
                row.get("object_type", ""),
                row.get("evidence", ""),
            ]
        )
        overlap = len(q & tokens(blob))
        if overlap:
            scored.append((overlap, row))
    scored.sort(key=lambda item: (-item[0], item[1].get("subject", ""), item[1].get("object", "")))
    return [row for _, row in scored[:limit]]


def format_context(rows: list[dict]) -> str:
    if not rows:
        return "NO_MATCHING_TRIPLES"
    lines = []
    for i, row in enumerate(rows, 1):
        evidence = (row.get("evidence") or "").replace("\n", " ")
        lines.append(
            f"{i}. ({row.get('subject_type')}) {row.get('subject')} "
            f"--{row.get('predicate')}--> ({row.get('object_type')}) {row.get('object')}\n"
            f"   polarity={row.get('polarity') or 'positive'}; "
            f"modality={row.get('modality') or 'none'}; evidence=\"{evidence[:240]}\""
        )
    return "\n".join(lines)


def ask(client: OpenAI, system: str, question: str, context: str | None) -> str:
    if system == "text_closed":
        prompt = (
            "Answer the exam question in one short phrase. "
            "If you do not know, reply exactly NOT_IN_GRAPH.\n\n"
            f"Question: {question}"
        )
    else:
        prompt = (
            "Answer the exam question using ONLY the retrieved knowledge-graph triples. "
            "If the triples do not contain enough support, reply exactly NOT_IN_GRAPH. "
            "Do not use outside medical knowledge. Answer in one short phrase.\n\n"
            f"Retrieved triples:\n{context}\n\n"
            f"Question: {question}"
        )
    response = client.chat.completions.create(
        model=MODEL_ID,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )
    return normalize(response.choices[0].message.content or "")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mode",
        choices=("n6", "n378", "compare"),
        default="compare",
        help="n6 = A2 baselines only; n378 = expanded graphs only; compare = both + text_closed",
    )
    parser.add_argument("--out-prefix", default="qa_results", help="evaluation/{prefix}.csv|.md|.json")
    return parser.parse_args()


def selected_systems(mode: str) -> list[str]:
    if mode == "n6":
        return ["text_closed", "graph_spacy_n6", "graph_llm_n6"]
    if mode == "n378":
        return ["text_closed", "graph_spacy_n378", "graph_llm_n378"]
    return [
        "text_closed",
        "graph_spacy_n6",
        "graph_llm_n6",
        "graph_spacy_n378",
        "graph_llm_n378",
    ]


def load_graphs(systems: list[str]) -> dict[str, list[dict]]:
    mapping = {
        "graph_spacy_n6": ("spacy", None),
        "graph_llm_n6": ("llm", None),
        "graph_spacy_n378": ("spacy", "n378"),
        "graph_llm_n378": ("llm", "n378"),
    }
    graphs: dict[str, list[dict]] = {}
    for system in systems:
        if not system.startswith("graph_"):
            continue
        extractor, tag = mapping[system]
        rows = load_triples(extractor, tag)
        if not rows:
            raise SystemExit(f"No triples for {system} at {extractor}/{tag}")
        graphs[system] = rows
        print(f"loaded {system}: {len(rows)} triples", flush=True)
    return graphs


def main() -> None:
    args = parse_args()
    systems = selected_systems(args.mode)
    client = OpenAI(api_key=load_api_key(), base_url=REALLMS_BASE_URL)
    with QUESTIONS.open(newline="", encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if row["key_type"] == "published_key"]

    graphs = load_graphs(systems)
    results = []

    for row in rows:
        qid = row["id"]
        question = row["question"]
        gold = row["answer"]
        print(f"== {qid} ==")
        for system in systems:
            context = None
            n_hits = 0
            if system.startswith("graph_"):
                hits = retrieve(graphs[system], question)
                n_hits = len(hits)
                context = format_context(hits)
            try:
                pred = ask(client, system if system == "text_closed" else "graph", question, context)
            except Exception as exc:  # noqa: BLE001
                pred = f"ERROR: {exc}"
            exam_ok = score_match(pred, gold)
            abstained = normalize(pred).upper() == "NOT_IN_GRAPH"
            results.append(
                {
                    "id": qid,
                    "scope": row["scope"],
                    "system": system,
                    "question": question,
                    "gold": gold,
                    "prediction": pred,
                    "retrieved_triples": n_hits,
                    "exam_correct": int(exam_ok),
                    "abstained": int(abstained),
                }
            )
            print(f"  {system}: {pred[:120]} | exam={exam_ok} abstain={abstained} hits={n_hits}")
            time.sleep(0.4)

    out_csv = OUT_DIR / f"{args.out_prefix}.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    summary = []
    for system in systems:
        subset = [r for r in results if r["system"] == system]
        exam = sum(r["exam_correct"] for r in subset)
        abstain = sum(r["abstained"] for r in subset)
        summary.append(
            {
                "system": system,
                "n": len(subset),
                "exam_correct": exam,
                "exam_accuracy": round(exam / len(subset), 3) if subset else 0,
                "abstained": abstain,
            }
        )

    out_json = OUT_DIR / f"{args.out_prefix}_summary.json"
    out_json.write_text(
        json.dumps(
            {
                "model": MODEL_ID,
                "mode": args.mode,
                "systems": summary,
                "n_questions": len(rows),
                "note": "Compare graph_spacy_n6/graph_llm_n6 (A2 sample) vs graph_*_n378 (expanded corpus).",
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    lines = [
        "# External exam run",
        "",
        f"Model: `{MODEL_ID}` on REALLMS, temperature 0. Mode: `{args.mode}`. "
        f"Questions: {len(rows)} items with a published key from `external_questions.csv`.",
        "",
        "Systems include the Assignment 2 six-paper graphs (`*_n6`) and the expanded corpus graphs (`*_n378`) so we can compare coverage after scaling.",
        "",
        "| System | Exam correct | Exam accuracy | Abstained |",
        "|---|---:|---:|---:|",
    ]
    for row in summary:
        lines.append(
            f"| `{row['system']}` | {row['exam_correct']}/{row['n']} | {row['exam_accuracy']:.3f} | {row['abstained']} |"
        )
    lines.extend(
        [
            "",
            "The closed-book text model may answer from pretraining. Graph systems may only use retrieved triples; `NOT_IN_GRAPH` is required when those triples do not support the answer.",
            "",
            f"Detailed answers are in `{out_csv.name}`.",
        ]
    )
    out_md = OUT_DIR / f"{args.out_prefix}.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", out_csv)
    print("wrote", out_json)
    print("wrote", out_md)


if __name__ == "__main__":
    main()
