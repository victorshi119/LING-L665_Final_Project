#!/usr/bin/env python
"""
Build paper_metadata.csv: authors, year and title for each of the 378 corpus texts, so that the
benchmark runner can show the model which paper a triple comes from and find the papers a
question names ("In Kuschmann and Lowit's study ...").

The corpus manifest (assignment2/sources_expand_n378.csv) has title and year but no
authors. Authors come from the public arXiv API (321 papers) and NCBI E-utilities esummary for
PubMed (57 papers); only the paper ids are sent. Year and title are kept from the manifest, so
they match Victor's graphs.

Usage: python fetch_paper_metadata.py [--manifest PATH] [--out PATH]
Output columns: doc_id, label (e.g. "Kuschmann & Lowit 2021", "Thoppil et al. 2017"), surnames
(all authors, "; "-separated, in order), year, title, split.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ATOM = "{http://www.w3.org/2005/Atom}"
UA = {"User-Agent": "l665-benchmark-metadata/1.0"}


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def arxiv_authors(ids: list[str]) -> dict[str, list[str]]:
    """arXiv id -> author full names, in order."""
    out: dict[str, list[str]] = {}
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        url = ("https://export.arxiv.org/api/query?"
               + urllib.parse.urlencode({"id_list": ",".join(batch), "max_results": len(batch)}))
        root = ET.fromstring(get(url))
        for entry in root.iter(ATOM + "entry"):
            abs_id = entry.findtext(ATOM + "id") or ""
            m = re.search(r"abs/(.+?)(v\d+)?$", abs_id)
            if not m:
                continue
            out[m.group(1)] = [a.findtext(ATOM + "name").strip() for a in entry.iter(ATOM + "author")]
        time.sleep(3)  # arXiv asks for at most one request every 3 seconds
    return out


def pubmed_authors(pmids: list[str]) -> dict[str, list[str]]:
    """PMID -> surnames, in order (esummary gives "Surname Initials")."""
    url = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?"
           + urllib.parse.urlencode({"db": "pubmed", "id": ",".join(pmids), "retmode": "json",
                                     "tool": "l665-benchmark"}))
    result = json.loads(get(url))["result"]
    out = {}
    for pmid in result.get("uids", []):
        names = []
        for a in result[pmid].get("authors", []):
            if a.get("authtype", "Author") != "Author":
                continue
            parts = a["name"].split()
            # drop the trailing initials ("Kuschmann A" -> "Kuschmann"; "Kaya Özçora GD" -> "Kaya Özçora")
            if len(parts) > 1 and re.fullmatch(r"[A-Z]{1,4}", parts[-1]):
                parts = parts[:-1]
            names.append(" ".join(parts))
        out[pmid] = names
    return out


def arxiv_id(doc_id: str) -> str:
    """arxiv_1811.11101 -> 1811.11101; old-style arxiv_cmp-lg_9506018 -> cmp-lg/9506018."""
    pid = doc_id.split("_", 1)[1]
    return pid if re.fullmatch(r"\d{4}\.\d{4,5}", pid) else pid.replace("_", "/", 1)


def surname_from_full(name: str) -> str:
    parts = [p for p in name.split() if p not in {"Jr", "Jr.", "Sr.", "II", "III"}]
    return parts[-1] if parts else name


def label(surnames: list[str], year: str) -> str:
    if not surnames:
        return f"(unknown authors) {year}".strip()
    if len(surnames) == 1:
        who = surnames[0]
    elif len(surnames) == 2:
        who = f"{surnames[0]} & {surnames[1]}"
    else:
        who = f"{surnames[0]} et al."
    return f"{who} {year}".strip()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    default_manifest = HERE.parent / "sources_expand_n378.csv"  # assignment2/ when run from assignment2/scripts/
    if not default_manifest.exists():
        default_manifest = HERE.parent / "expansion" / "sources_expand_n378.csv"
    ap.add_argument("--manifest", type=Path, default=default_manifest)
    ap.add_argument("--out", type=Path, default=HERE / "paper_metadata.csv")
    args = ap.parse_args()
    with args.manifest.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    arx = [arxiv_id(r["doc_id"]) for r in rows if r["doc_id"].startswith("arxiv_")]
    pmd = [r["doc_id"].split("_", 1)[1] for r in rows if r["doc_id"].startswith("pubmed_")]
    a_names = arxiv_authors(arx)
    p_names = pubmed_authors(pmd)
    missing = []
    with args.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["doc_id", "label", "surnames", "year", "title", "split"])
        w.writeheader()
        for r in rows:
            src, pid = r["doc_id"].split("_", 1)
            if src == "arxiv":
                surnames = [surname_from_full(n) for n in a_names.get(arxiv_id(r["doc_id"]), [])]
            else:
                surnames = p_names.get(pid, [])
            if not surnames:
                missing.append(r["doc_id"])
            w.writerow({"doc_id": r["doc_id"], "label": label(surnames, r.get("year", "")),
                        "surnames": "; ".join(surnames), "year": r.get("year", ""),
                        "title": r.get("title", ""), "split": r.get("split", "")})
    print(f"{args.out.name}: {len(rows)} papers; no authors found for {len(missing)}: {' '.join(missing)}")


if __name__ == "__main__":
    main()
