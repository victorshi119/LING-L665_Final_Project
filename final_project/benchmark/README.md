# Corpus-grounded QA benchmark: how it was built

Team: Victor Shi and Shintaro Sakai, L665 (Fall 2026). Status: **version 2, frozen 2026-12-04**
(`benchmark_v2.json`, 69 questions, all marked Keep by the human reviewer; see 'Human verification').
Version 1 (`benchmark_v1.json`) is kept unchanged for reference.
This file records every step, so that the benchmark can be checked and reproduced. The motivation is in `../benchmark_motivation.md`.


> **In the repository:** the paper texts (`texts/`), the generated candidates with search hits
> (`candidates.json`, `candidates.md`, `expansion/expansion_candidates.json`), the verification pages
> and results, and `logs/` are kept locally and not included. The scripts regenerate the candidates
> from the texts.

## Decisions

| Date | Decision | By | Reason |
| --- | --- | --- | --- |
| 2026-12-02 | Build a benchmark of questions answerable (or provably not answerable) from our papers, alongside the external quiz | Shintaro | The quiz tests textbook knowledge our papers do not contain, so it cannot judge the graphs (see the motivation) |
| 2026-12-02 | Use Victor's six papers as the corpus | Shintaro | The same graphs were used in the quiz run, so the quiz and the benchmark results can be compared directly |
| 2026-12-02 | Gold answers are drafted by Claude Code but count only after a human verifies them | Shintaro | Unverified LLM-written gold answers would make the evaluation of LLM-based systems circular |
| 2026-12-02 | Shintaro is the only human reviewer | Shintaro | Team decision; with one reviewer there is no inter-annotator agreement (see Next steps) |
| 2026-12-02 | Every proposed answer records its paper, location (line and section) and the exact supporting sentence, plus how it was found | Shintaro | Transparency and fast human verification |
| 2026-12-02 | An independent AI agent audits every question and step before the human check | Shintaro | A second check by a reviewer that did not draft the questions |
| 2026-12-04 | Adapt the benchmark to Victor's full-corpus graphs (378 texts: 363 in the graphs, 15 held out) | Shintaro | Victor rebuilt both graphs over the full corpus; questions built from six papers alone would undersell the project |
| 2026-12-04 | Reword 8 corpus-wide questions to name the six papers; retire the 7 not-in-corpus questions; add 24 questions from the full corpus (`expansion/`) | Shintaro | Their gold answers were checked against six papers only (see 'Adapting to the full corpus') |

## Corpus

The six papers from Victor's Assignment 2 sample (`sources.csv`):

| doc_id | Year | Paper | License |
| --- | --- | --- | --- |
| pubmed_32604092 | 2021 | Kuschmann & Lowit, Pausing and Sentence Stress in Children with Dysarthria due to Cerebral Palsy | CC BY-NC |
| pubmed_29184336 | 2017 | Thoppil et al., Speech Signal Analysis and Pattern Recognition in Diagnosis of Dysarthria | CC BY-NC-SA |
| pubmed_33190131 | 2021 | Calvo et al., Evaluation of an Automatic Speech Recognition Platform for Dysarthric Speech | publisher copyright |
| arxiv_1506.02170 | 2015 | Rughani & Shivakrishna, Hybridized Feature Extraction and Acoustic Modelling Approach for Dysarthric Speech Recognition | arXiv license |
| arxiv_1811.11101 | 2018 | Millet & Zeghidour, Learning to Detect Dysarthria from Raw Speech | arXiv license |
| arxiv_1907.04743 | 2019 | Korzekwa et al., Interpretable Deep Learning Model for the Detection and Reconstruction of Dysarthric Speech | arXiv license |

None of the six is plain CC BY, and most of these licenses do not allow redistribution. The texts
therefore stay on the cluster and must not be pushed to the public team repo. Any LLM processing of
them should use IU's REALLMS service rather than an outside API.

Only one paper is about CP itself. The others cover the clinical and acoustic description of
dysarthria and speech technology for dysarthric speech. The papers date from 2015–2021, so this
benchmark cannot test the recency argument in the motivation.

**Reference texts.** `texts/` holds copies of the six papers from the Assignment 1 corpus
(`ner_assignment1/texts/`, exported from the shared course corpus). They are byte-identical to
those files, and their word and character counts match Victor's records. All line numbers refer to
these copies. Victor's own copies are in a folder not readable from Shintaro's account, so a direct
comparison was not possible.

## Drafting the questions

Done by Claude Code on 2026-12-02:

1. Read all six papers in full.
2. Drafted 48 questions. After the independent review there are 52 (see below):

   | Type | Count | Tests |
   | --- | ---: | --- |
   | single_fact | 17 | looking up one stated fact |
   | list | 12 | collecting all items across one or more papers; "used" vs. "only mentioned" |
   | multi_hop | 4 | combining two facts (two of them within one paper) |
   | qualifier | 6 | negation, hedging, and facts attributed to cited work |
   | out_of_schema | 6 | numbers and results |
   | not_in_corpus | 7 | the correct answer is NOT_IN_CORPUS |

3. Wrote each question from the paper text itself, not from the extracted graphs, so that the
   benchmark does not favour what our extractors happened to find.
4. For each question, recorded the proposed answer, every supporting quote, how it was found, and
   notes on possible ambiguity and on acceptable alternative answers (`draft_questions.json`).
5. Each question also records `graph_relation`: the relation in Victor's graph schema (has_feature,
   measures, treats, evaluated_on, applied_to) that a graph would need to answer it, or none. **14
   of the 52 questions fall inside that schema** (has_feature 5, evaluated_on 5, measures 3,
   applied_to 1). Results can therefore be reported separately for questions the graphs were
   designed to answer and for those they were not.
6. Coverage: every paper is covered by 8 to 12 questions (pubmed_29184336 12, pubmed_32604092 11,
   pubmed_33190131, arxiv_1811.11101 and arxiv_1907.04743 10 each, arxiv_1506.02170 8), and 9
   questions need more than one paper.

## Automatic checks

[check_candidates.py](check_candidates.py) checks the drafts against `texts/` and writes
`candidates.json` and the readable `candidates.md`:

- **Quotes:** every evidence quote must occur in its paper word for word (ignoring line breaks and
  spacing) and be at least three words long. The script records its line number and section.
  Sections come from `sections.json`, a hand-made list of each paper's headings; the script
  confirms that each heading occurs on its line.
- **Searches:** for list and not-in-corpus questions it searches all six papers for the listed terms
  and records every distinct matching line.
  - Terms match whole words ("WER" does not match "were").
  - A trailing `*` marks a prefix ("MFCC*" matches "MFCCs").
  - Spaces in a term match line breaks too.
- **Result:** 52 questions, 89 quotes, all found; all 95 headings confirmed.
  - Five not-in-corpus questions have no hits.
  - U04's 4 matching lines all mention TORGO and none mentions a word error rate.
  - U07's 3 lines are a general mention of "pharmacological interventions" and the author name
    Drugman.

  Both are explained in the questions' notes.
- **An earlier version had bugs.** It matched substrings ("WER" in "were"), guessed section
  headings from short lines (15 wrong labels) and overcounted hits. The independent review found
  these; they are fixed.

## Problems found in the papers

Some papers contradict themselves or have errors, which matters for questions about numbers:

- **arxiv_1506.02170:**
  - It says 19 subjects were recorded but lists 16.
  - Its conclusion says accuracy and training time both fall as the number of features increases;
    Table II contradicts both.
  - The sys128 training time is misadded.
  - It writes "sys132" for sys128.
  - The best rate is 98.28% in the abstract and 98.03% in Table II. This is probably the system
    with and without the genetic algorithm, although both are given the same training time.

  No numeric question uses this paper.
- **pubmed_33190131:** mPASS word accuracy for dysarthric speakers is 88.7% in the Results and 88.6%
  in the Discussion; sentence accuracy is 98.6% vs. 98.5%. Question R02 accepts 88.6 or 88.7.
- **pubmed_32604092:** the age range of the typically developing group is given as 7–20, but one
  child (TD8) is 6.
- **pubmed_29184336:** two reported percentages are impossible for their group sizes (4% of 14
  spastic cases; 46.7% of 25 normal subjects).
- **arxiv_1811.11101:** it mentions four severity groups, but its Table 2 shows three severity
  labels.
- **Different descriptions of the same database:** UA-Speech has 15 dysarthric speakers in
  arxiv_1907.04743 and 19 (16 listed) in arxiv_1506.02170. Question M01 asks for the 2019 paper's
  figure.

## Independent review

A separate AI agent, which did not draft the questions, audited every question against the full
papers and checked the steps above. It found:

- no gold answer that is plainly wrong;
- 13 questions with problems: 1 incomplete list, 3 ambiguous questions, 9 minor issues;
- the checker bugs described above;
- relation labels taken from the wrong schema;
- statements in the motivation that did not fit the six-paper corpus;
- an error in the license statement given to the user.

Its full report and every change made in response are in [review_by_agent.md](review_by_agent.md).
The question edits are scripted in [apply_review_fixes.py](apply_review_fixes.py), and the
pre-review drafts are kept in `logs/`.

## Adapting to the full corpus (2026-12-04)

Victor's graphs now cover 363 papers (manifest: `expansion/sources_expand_n378.csv`; our six are in
the graph split). The same 378 texts are in `ner_assignment1/texts/`. Keyword searches over them showed:

- **Eight questions asked about "the corpus" or "each paper"** (L01-L06, L12, M01), but their gold
  lists came from six papers (110 graph papers mention UA-Speech, 67 MFCC, 25 Praat, 181 cerebral
  palsy). `apply_n378_fixes.py` rewords them to name the six papers; the gold answers do not change.
- **All seven NOT_IN_CORPUS questions broke.** U01, U03-U06 are answerable in the full corpus;
  U02 (LSVT LOUD) and U07 (medication) have hedged or cited answers. They are retired, with reasons,
  in `retired_questions.json`; a backup of the file before the change is in `logs/`.
- **24 new questions** from seven further papers, cross-paper questions, and not-in-corpus questions
  with zero hits in all 378 texts: `expansion/` (its README has the details; `check_expansion.py`
  checks every quote and search term against all 378 texts).

The original file now has 45 questions (89 quotes, all found by `check_candidates.py`); with the
expansion the benchmark has 69. Round-2 human check: `make_round2_page.py` builds
`verification_page_round2.html` (the 8 reworded and 24 new questions; published as a private page
with its own database, so round-1 verdicts stay as they were).

## Human verification

Shintaro checked each question on a private verification page, marking it Keep, Fix (with the
correction) or Drop (with a reason). Verdicts are stored in the page's database under
`reviews/<reviewer id>/items/<question id>` and exported to `verification_results/`.

| Round | Date | Page | Questions | Verdicts | Time from first to last verdict |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-02 (US evening) | `verification_page.html` (`make_verification_page.py`) | the original 52 | 52 Keep | 100 s |
| 2 | 2026-12-04 | `verification_page_round2.html` (`make_round2_page.py`) | 8 reworded + 24 new | 32 Keep | 13.6 min, in bursts: long pauses (up to 4 min) followed by quick runs of verdicts |
| 3 | 2026-12-04 | `verification_page_round3.html` (`make_round3_page.py`) | 9 expansion questions revised after the agent review | 9 Keep | 28 min |

The timestamps record only when each verdict was clicked, not the reading done before the first
click. With a single human reviewer there is no inter-annotator agreement; the independent AI review
is a second check, but not a human one. Both are reported as limitations.

`make_v1.py` freezes the verified set as `benchmark_v1.json` (69 questions, 118 quotes; each
question's latest verdict, which must be Keep). SHA-256 of the frozen file:
`828443502ba6c28d086e92a8b00061f05534e685f6dd52d1694aa3dbd8bbc56c`. Do not tune the extractors
or prompts on it.

**After v1 (2026-12-04):** an independent agent reviewed the 24 expansion questions
(`expansion/review_by_agent_expansion.md`; 15 fine, 9 needing fixes, none plainly wrong).
`expansion/apply_expansion_review_fixes.py` revised those nine (E05, E07, E10, E11, E12, E14,
E15, E16, E21) in the drafts; types and counts are unchanged, and the quotes grow from 118 to 122.
Shintaro re-checked them in round 3 (all Keep), and `make_v2.py` froze the result as
`benchmark_v2.json` (69 questions, 122 quotes). SHA-256:
`322e7d48bea1c73f5a4d70e4650d29475792619c0df604f29e7955e0140fdf83`. Use version 2 for the
evaluation; `benchmark_v1.json` is unchanged.

| Type | single_fact | list | multi_hop | qualifier | out_of_schema | not_in_corpus | total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Questions | 22 | 14 | 6 | 11 | 10 | 6 | 69 |

## Next steps

1. Run `runner/run_benchmark.py` on `benchmark_v2.json` (closed-book, spaCy graph and LLM graph,
   363 papers, same generator); see `runner/README.md`. It shows each triple's paper to the
   generator and scores per question type and strength, with the evidence checks.

## Files

| File | Content |
| --- | --- |
| `sources.csv` | metadata of the six papers |
| `texts/` | the six reference texts (not for redistribution) |
| `draft_questions.json` | the drafted questions |
| `sections.json` | the section headings of each paper, with line numbers |
| `check_candidates.py` | quote and search checks |
| `candidates.json`, `candidates.md` | drafts with line numbers, sections and search hits (generated) |
| `review_by_agent.md` | the independent review and the changes made in response |
| `apply_review_fixes.py` | the scripted question edits after the review |
| `logs/` | check job output and the pre-review drafts |
