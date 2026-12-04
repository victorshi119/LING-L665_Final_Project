# Expansion questions: beyond the six papers

Status: **verified and frozen** in `../benchmark_v2.json` (2026-12-04). Drafted by Claude Code at
Shintaro's request; checked by Shintaro in round 2, reviewed by an independent agent
(`review_by_agent_expansion.md`), and nine questions revised and re-checked in round 3.

## Why

Victor rebuilt both knowledge graphs over the full corpus: 378 texts, of which 363 are in the
graph and 15 are held out for an open-book text baseline (`sources_expand_n378.csv`, copied from
github.com/victorshi119/LING-L665_Final_Project, `assignment2/`, commit 6881b38). The original 52
questions come from six papers only. These questions add papers from the rest of the graph,
cross-paper questions, and not-in-corpus questions checked against all 378 texts.
E21-E24 (added the same day) replace the seven retired not-in-corpus questions U01-U07 of the
original set (see `../apply_n378_fixes.py` and `../retired_questions.json`).

## Papers

All papers are in the graph split (none is in the RAG holdout). Texts: `ner_assignment1/texts/`.

| doc_id | Year | Paper | License | Questions |
| --- | --- | --- | --- | --- |
| pubmed_35262181 | 2022 | Long et al., Longitudinal change in speech classification between 4 and 10 years in children with CP | CC BY | E01-E03, E16, E17 |
| pubmed_30705241 | 2019 | Pennington et al., Internet delivery of intensive speech and language therapy for children with CP: a pilot RCT | CC BY-NC | E04, E05, E16, E17 |
| pubmed_33819974 | 2021 | Kaya Özçora & Bektaş, The relationship between breast milk intake and speech in children with CP | CC BY | E06, E17 |
| pubmed_36892950 | 2023 | Hustad et al., Developmental cut-points for atypical speech intelligibility in children with CP | CC BY | E07, E08 |
| pubmed_41530369 | 2026 | Van Niel et al., Childhood motor speech disorders: who to prioritise for genetic testing | CC BY | E09, E10 |
| arxiv_2605.02782 | 2026 | Moure et al., When audio-language models fail to leverage multimodal context for dysarthric speech recognition | CC BY | E11-E13 |
| arxiv_2406.08568 | 2024 | Leung et al., Training data augmentation for dysarthric ASR by text-to-dysarthric-speech synthesis | CC BY | E14, E15 |
| arxiv_1811.11101 | 2018 | Millet & Zeghidour (one of the original six) | arXiv license | E15 |
| arxiv_1612.07608 | 2016 | Dubey et al., EchoWear: smartwatch technology for voice and speech treatments in PD | arXiv license | E21 |
| pubmed_41518136 | 2026 | Rodriguez-Porcel et al., Voice and speech in atypical parkinsonian disorders | see manifest | E21 |

How the papers were chosen: graph split only; not one of the original six; mostly CC BY; a mix of
clinical CP studies and speech-technology papers; two from 2026 so that recency can be tested.
Three papers share the Viking Speech Scale, which makes a corpus-wide question (E17) possible.

## Questions (24)

| Type | Count | Ids |
| --- | --- | --- |
| single_fact | 5 | E01, E04, E07, E13, E14 |
| qualifier | 5 | E02, E05, E08, E11, E21 (attribution; replaces U02) |
| out_of_schema (numbers) | 4 | E03, E06, E09, E12 |
| list | 2 | E10 (one paper), E17 (whole corpus) |
| multi_hop | 2 | E15 (links an original paper to a new one), E16 |
| not_in_corpus | 6 | E18, E19, E20, E22, E23, E24 |

Every question names its paper by first author and year plus a topic phrase, because with 363
papers the paper must be identifiable from the question.

## Steps

1. Read the abstract, methods and results of each paper and drafted questions with exact quotes
   (`draft_questions_expansion.json`, same fields as `../draft_questions.json`).
2. Not-in-corpus topics: tried about 30 candidate topics against all 378 texts and kept only topics
   with zero hits (selective dorsal rhizotomy, acupuncture, stem cell therapy; then hyperbaric oxygen,
   Friedreich's ataxia and constraint-induced therapy, abbreviations included). "Music therapy" also
   had zero hits but was dropped, because eight papers mention singing; Duchenne was dropped because
   nine papers mention muscular dystrophy.
3. `check_expansion.py` checks that every quote occurs exactly once in its paper and runs every search
   term over all 378 texts. Result: 29/29 quotes found once; E17's terms hit exactly the three listed
   papers; E21's terms hit four papers, all read (two cite LSVT LOUD's efficacy from other work, two
   only name it); E18-E20 and E22-E24 hit nothing (`check_report.md`). It also writes
   `expansion_candidates.json`, the input to `../make_round2_page.py`.

Run: `module load python/3.12.4 && python check_expansion.py` (the system python3 is 3.6, too old).

## Known limits

- A keyword search cannot prove that something is absent; E17-E24 are complete only up to their
  search terms.
- In E16/E17, Pennington et al.'s Table 1 row for the Viking Speech Scale lost one group's value in
  text extraction.
- Three of these papers (pubmed_33819974, 35262181, 36892950) were in Shintaro's Assignment 2
  review sample. That does not affect Victor's graphs, which were not developed on them.
- One human reviewer (Shintaro), as for the original questions.
