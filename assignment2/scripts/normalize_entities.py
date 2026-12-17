#!/usr/bin/env python
"""Normalize entity labels in Assignment-2 triple JSONL files.

Merges surface forms using:
  1. Assignment-1 glossary aliases (ner/glossary.json)
  2. Hand clusters for duplicates highlighted in the final presentation
     (speech rate / stress / monopitch / intelligibility case variants)
  3. Case- and punctuation-insensitive fallback onto an already-seen label

Writes <extractor>_triples_<in-tag>_norm.jsonl plus a merge map CSV, without
changing evidence, polarity, modality, or doc_id. Default in-tag is n378.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import ROOT, load_triples, slug, write_triples  # noqa: E402

GLOSSARY = ROOT.parent / "ner" / "glossary.json"

# Presentation / Studio duplicates (speaker script): map variants → canonical.
# Type-scoped so we do not collapse SPEECH_TECH / ASSESSMENT names into features.
HAND_CLUSTERS: dict[str, dict[str, str]] = {
    "SPEECH_FEATURE": {
        "speech rate": "speech rate",
        "speaking rate": "speech rate",
        "rate of speech": "speech rate",
        "articulation rate": "speech rate",
        "slow speech rate": "speech rate",
        "slower speech rate": "speech rate",
        "slowed speech rate": "speech rate",
        "reduced speech rate": "speech rate",
        "decreased speech rate": "speech rate",
        "lower speech rate": "speech rate",
        "lower speech rates": "speech rate",
        "very low speech rate": "speech rate",
        "fast speech rate": "speech rate",
        "increased speech rate": "speech rate",
        "variable speech rate": "speech rate",
        "irregular speech rate": "speech rate",
        "uncontrolled speech rate": "speech rate",
        "speech rate reduction": "speech rate",
        "monopitch": "monopitch",
        "f0 monotonicity": "monopitch",
        "pitch monotonicity": "monopitch",
        "monotonicity": "monopitch",
        "monotonic speech": "monopitch",
        "excess and equal stress": "excess and equal stress",
        "excessive stress on all syllables": "excess and equal stress",
        "equal and even stress": "excess and equal stress",
        "equal and even stress/duration of syllables": "excess and equal stress",
        "equal stress": "excess and equal stress",
        "intelligibility": "speech intelligibility",
        "speech intelligibility": "speech intelligibility",
        "intelligibility of speech": "speech intelligibility",
        "reduced intelligibility": "speech intelligibility",
        "reduced speech intelligibility": "speech intelligibility",
        "low intelligibility": "speech intelligibility",
        "low speech intelligibility": "speech intelligibility",
        "impaired intelligibility": "speech intelligibility",
        "poor intelligibility": "speech intelligibility",
        "degraded speech intelligibility": "speech intelligibility",
        "decreased speech intelligibility": "speech intelligibility",
        "unintelligibility": "speech intelligibility",
    },
    "DISORDER": {
        "cerebral palsy": "cerebral palsy",
        "cerebral palsy (cp)": "cerebral palsy",
        "ataxic dysarthria": "ataxic dysarthria",
        "hypokinetic dysarthria": "hypokinetic dysarthria",
        "spastic dysarthria": "spastic dysarthria",
        "flaccid dysarthria": "flaccid dysarthria",
        "hyperkinetic dysarthria": "hyperkinetic dysarthria",
        "mixed dysarthria": "mixed dysarthria",
        "dysarthria": "dysarthria",
    },
}


def norm_key(text: str) -> str:
    """Casefold + collapse punctuation so 'F0 monotonicity' matches 'f0-monotonicity'."""
    return re.sub(r"[^a-z0-9]+", " ", (text or "").casefold()).strip()


def load_glossary_maps(path: Path) -> tuple[dict[str, dict[str, str]], dict[str, str]]:
    """Return (type -> alias_key -> canonical_label, concept_id by canonical)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    by_type: dict[str, dict[str, str]] = defaultdict(dict)
    concept_ids: dict[str, str] = {}
    for entry in data.get("entries", []):
        etype = entry["concept_label"]
        terms = list(entry.get("term") or [])
        if not terms:
            continue
        canonical = terms[0]
        concept_ids[f"{etype}|{norm_key(canonical)}"] = entry.get("id", "")
        aliases = terms + list(entry.get("acronym") or [])
        for alias in aliases:
            key = norm_key(alias)
            if key:
                by_type[etype][key] = canonical
    return by_type, concept_ids


def build_alias_table(glossary_by_type: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    """Glossary first, then hand clusters (hand wins on conflict for presentation fixes)."""
    table: dict[str, dict[str, str]] = defaultdict(dict)
    for etype, mapping in glossary_by_type.items():
        table[etype].update(mapping)
    for etype, mapping in HAND_CLUSTERS.items():
        for alias, canonical in mapping.items():
            table[etype][norm_key(alias)] = canonical
            table[etype][norm_key(canonical)] = canonical
    return table


def canonicalize(
    label: str,
    etype: str,
    alias_table: dict[str, dict[str, str]],
    seen_canon: dict[tuple[str, str], str],
) -> tuple[str, str]:
    """Return (canonical_label, rule)."""
    key = norm_key(label)
    if not key:
        return label, "empty"

    typed = alias_table.get(etype, {})
    if key in typed:
        return typed[key], "glossary_or_hand"

    # Case / punctuation fold onto a label already chosen for this type+key.
    slot = (etype, key)
    if slot in seen_canon:
        return seen_canon[slot], "casefold_merge"

    # Title-ish cleanup: keep original wording but normalize whitespace.
    cleaned = re.sub(r"\s+", " ", label.strip())
    # Prefer lowercase for known single-token disorders/features already in table values.
    seen_canon[slot] = cleaned
    return cleaned, "unchanged"


def normalize_rows(
    rows: list[dict],
    alias_table: dict[str, dict[str, str]],
) -> tuple[list[dict], list[dict], dict]:
    seen_canon: dict[tuple[str, str], str] = {}
    out: list[dict] = []
    merges: list[dict] = []
    stats = Counter()
    unique_before = set()
    unique_after = set()

    for row in rows:
        new = dict(row)
        for side, typ_key in (("subject", "subject_type"), ("object", "object_type")):
            raw = row.get(side) or ""
            etype = row.get(typ_key) or ""
            unique_before.add((etype, slug(raw)))
            canon, rule = canonicalize(raw, etype, alias_table, seen_canon)
            unique_after.add((etype, slug(canon)))
            stats[rule] += 1
            if norm_key(raw) != norm_key(canon) or raw != canon:
                merges.append(
                    {
                        "side": side,
                        "type": etype,
                        "raw": raw,
                        "canonical": canon,
                        "rule": rule,
                        "doc_id": row.get("doc_id", ""),
                        "predicate": row.get("predicate", ""),
                    }
                )
            new[side] = canon
            new[f"{side}_canonical_rule"] = rule
        out.append(new)

    summary = {
        "n_triples": len(rows),
        "unique_entities_before": len(unique_before),
        "unique_entities_after": len(unique_after),
        "label_rewrites": len(merges),
        "rules": dict(stats),
    }
    return out, merges, summary


def write_merge_map(path: Path, merges: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Aggregate raw→canonical counts for a readable map.
    agg: dict[tuple[str, str, str, str], int] = Counter()
    for m in merges:
        agg[(m["type"], m["raw"], m["canonical"], m["rule"])] += 1
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["type", "raw", "canonical", "rule", "count"])
        for (etype, raw, canon, rule), count in sorted(agg.items(), key=lambda x: (-x[1], x[0][0], x[0][1])):
            writer.writerow([etype, raw, canon, rule, count])


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tag", default="n378", help="input tag (default n378)")
    ap.add_argument(
        "--out-tag",
        default=None,
        help="output tag (default: <tag>_norm)",
    )
    ap.add_argument("--extractors", nargs="+", default=["spacy", "llm"])
    ap.add_argument("--glossary", type=Path, default=GLOSSARY)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out_tag = args.out_tag or f"{args.tag}_norm"
    glossary_by_type, _ = load_glossary_maps(args.glossary)
    alias_table = build_alias_table(glossary_by_type)

    summaries = []
    for extractor in args.extractors:
        rows = load_triples(extractor, args.tag)
        if not rows:
            print(f"skip {extractor}: no triples for tag={args.tag}", flush=True)
            continue
        normalized, merges, summary = normalize_rows(rows, alias_table)
        out_path = write_triples(extractor, normalized, out_tag)
        map_path = ROOT / "evaluation" / f"entity_merge_map_{extractor}_{out_tag}.csv"
        write_merge_map(map_path, merges)
        summary_path = ROOT / "evaluation" / f"entity_norm_summary_{extractor}_{out_tag}.json"
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        print(
            f"{extractor}: {summary['n_triples']} triples; "
            f"entities {summary['unique_entities_before']} → {summary['unique_entities_after']}; "
            f"rewrites={summary['label_rewrites']} → {out_path.name}; map={map_path.name}",
            flush=True,
        )
        summaries.append({"extractor": extractor, **summary})

    all_path = ROOT / "evaluation" / f"entity_norm_summary_{out_tag}.json"
    all_path.write_text(json.dumps(summaries, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {all_path}")


if __name__ == "__main__":
    main()
