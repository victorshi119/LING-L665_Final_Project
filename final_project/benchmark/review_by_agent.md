# Independent review of the draft benchmark

Reviewer: a separate Claude Code agent with a fresh context, which did not draft the questions. It
was asked to check every question against the full papers, and to audit the other steps: corpus
selection, copied texts, the checker script, and the claims in the motivation section. It read
files only and changed nothing. Date: 2026-12-02. The report is reproduced unedited below; the
changes made in response are listed at the end.

---

**Summary:** 35 of the 48 questions have no content problems and 13 have problems: 1 incomplete, 3 ambiguous, 9 minor. None of the gold answers is plainly wrong. The most serious issue is L04 (causes of dysarthria), which misses two causes that the papers state explicitly with "due to". The drafter's own "due to" search found both, but they were left out of the answer. Outside the questions there are two other significant problems. The license statement given to the user is wrong: all six papers are non-CC-BY, and three of them, not two, are arXiv. Also, 15 of the 72 quotes have wrong section labels in candidates.json.

I read all six papers in full, and checked every quote independently: each one occurs exactly once in its paper. All 72 line numbers in candidates.json are correct; I checked every one, not only 15.

## Questions with problems

| id | severity | what is wrong | evidence | suggested fix |
|---|---|---|---|---|
| L04 | incomplete (also ambiguous) | The list misses "hereditary ataxia" and "lower motor neuron (LMN) paralysis of vocal cord". Both are stated with "due to" and appear in the drafter's own search hits. The question is open-ended, so other borderline items exist: "brain injuries" (32604092:43), "motor neuron diseases" (33190131:43, but that sentence is about limb motor function) and "parkinsonism" (29184336:61). The cerebral palsy evidence quote is a prevalence sentence, not a cause sentence. The search term "cause" (whole-word match) misses "causes" (1811.11101:73). | pubmed_32604092:43 "a group of 10 adults with dysarthria due to hereditary ataxia"; pubmed_29184336:38 "Flaccid dysarthria due to lower motor neuron (LMN) paralysis of vocal cord" | Add both items, or state an inclusion rule. Use 32604092:3/15 ("dysarthria due to cerebral palsy") as the CP evidence. Use `caus*` as the search term. |
| Q02 | ambiguous | Thoppil's background section (citing Darley) says pitch break occurs in spastic dysarthria, so "pitch break" is a defensible competing answer. A graph may hold (spastic dysarthria, has_feature, pitch break). | pubmed_29184336:26 "Spastic dysarthria is characterized by … Pitch break can be seen" | Ask for "Thoppil et al.'s own pattern-recognition result". |
| M02 | ambiguous; not really multi-hop | The first hop (ataxic CP) is given in the question, so it only asks for one fact from Thoppil. Competing answers exist: "pronounced pitch fluctuations" (cited from Ackermann) and monotonicity, which was found in 57% of ataxic cases. | 29184336:61 and :110 "pronounced pitch fluctuations … ataxic dysarthria"; :98 "F0 flat or motononicity … 57% of ataxic dysarthria" | Make the system find the CP subtype itself, and restrict the answer to the study's own finding. |
| Q03 | minor (ambiguous) | Speech duration also rises with severity. The F2/F1 range, which is included in the gold answer, is never called significant. | 29184336:98 "duration of speech in seconds increases as clinical severity increases" | Gold answer = formant range. Mention duration in the notes. |
| Q08 | minor (ambiguous) | The hybrid approach and using fewer feature vectors are also said to increase performance. The paper names the GA target in different ways: "posterior probability", "HMM parameter", "observation probabilities". | 1506.02170:125 "hybridized approach … found to increase the system performance"; :109 | Ask "what optimization was added to the baseline". |
| Q09 | minor (unsupported detail) | The paper never says "12-coefficient"; it says "12-Log RASTA PLP … frame length equal to 12" and "13 features per frame". The paper's own arithmetic is also wrong (13×12 = 156, not 126). | 1506.02170:51 | Answer: "Log RASTA PLP ('12-Log RASTA PLP'), hybridized with an ANN". |
| L02 | minor (unsupported) | The quotes do not support "70 subjects", "35 participants" or "Italian". 35 people were enrolled but only 34 analysed (participant #5 was excluded). The item is free text and hard to score. | 33190131:53 "Thirty-five subjects"; :91 "participant #5 … excluded"; :67 "Italian language"; 29184336:11 "seventy subjects" | Add these quotes and write "35 recorded / 34 analysed". |
| L05 | minor (how_found inaccurate) | The answer is correct, but the whole-word term "MFCC" does not match "MFCCs". The Millet evidence line is therefore not among the recorded hits, so "searched … checked each hit" cannot be how it was found. | 1811.11101:77 "12 MFCCs" (and :17) are missing from search_hits | Add `MFCC*` and rerun. |
| R03 | minor (duplicate) | Same answer and same quote as Q12. | 1811.11101:95 | Drop it, or ask a different number. |
| N02 | minor | "Yes" holds at group level, but CP7 is an individual exception. Nothing is negated, hedged or attributed, so "qualifier" is a weak type label. | 32604092:129 "all children with CP (except CP7)" | Add "as a group"; consider relabelling. |
| U01 | minor (note) | "predate these models' use for dysarthric speech" cannot be checked from the corpus. wav2vec 2.0 (2020) is older than the two 2021 papers. The answer NOT_IN_CORPUS is correct. | — | Replace with "none of the six mentions them". |
| Q06 | minor | The question asks for an "acoustic model" but the answer describes an ASR system. A more precise acoustic-model answer is in the paper. | 33190131:65 "single HMM with three states and four or eight mixtures per state" | Accept both answers. |
| M03 | minor (type label) | The chain is inside one paper, two sentences apart (M04 is similar). This is weak multi-hop. | 1811.11101:73 | Relabel, or keep and note it. |

### Issues affecting many questions

**Relation labels.** "outperforms" (Q05, Q12, Q13), "used_for" (Q06, Q09), "associated_with" (Q03), "improves" (Q08) and "causes" (L04) come from Shintaro's `kg_assignment2/schema.md`. Victor's schema and graphs contain only has_feature, applied_to, measures, evaluated_on and treats (checked in llm_triples: 186 triples; spacy_triples: 29). If the benchmark runs on Victor's graphs, these questions are effectively out of schema. Q13 "outperforms" is also only half true: at speaker level all three systems score 0.929 (1907.04743:111–113).

**Wrong section labels in candidates.json (15 quotes; line numbers are fine).**

| Questions | Line | Recorded section | Correct section |
|---|---|---|---|
| Q11 (×2), Q12, R03 | 1811:99 and :95 | "D" | 3. Experimental setup |
| Q15 (×2), N06, N07 (×2) | 1907:135, 143, 127 | "Speaker level" | 4.4 Reconstruction of dysarthric speech |
| Q03, N03 | 29184336:120, 118 | "Ataxic dysarthria - F0 break [Figure 2]" | Discussion |
| M02 | 29184336:107 | "Spastic dysarthria - F0 jitter [Figure 1]" | Discussion |
| L04 (×2) | 29184336:36–37 | "For reprints contact: reprints@medknow.com" | Introduction, "Dysarthric speech characteristics" |
| L02 | 33190131:67 | "C. mPASS platform" | D. Experimental setup |

**Paper inconsistencies (1f).** I confirmed the drafter's flags:
- arxiv_1506.02170: Table I lists 16 subjects while the text says 19 (:69). The conclusion says WRA and training time both fall as feature vectors increase; Table II contradicts both (sys64 96.63 > sys32 96.21; sys128 3:44:51 > sys32 and sys64). The sys128 total is also misadded: 1:01:13 + 2:43:46 = 3:44:59, not 3:44:51.
- 98.28 vs 98.03 is probably not a contradiction. Table II looks like the non-GA systems, because the conclusion's 96.21 and 96.63 for sys32/sys64 match it. That makes 98.03 = sys16 and 98.28 = sys16 + GA, although both are given the same 5:30:17 training time.
- pubmed_33190131: 88.7 (:95) vs 88.6 (:109) confirmed.

New ones I found:
- pubmed_33190131: sentence accuracy 98.6 (:95) vs 98.5 (:109).
- arxiv_1506.02170: "sys132" for sys128 (:61); "455 distinct … 3 repetition of 155" (:67).
- pubmed_32604092: TD age range is given as "7-20" (:81), but TD8 is 6 (:68), and :205 says "at least 7".
- pubmed_29184336: "4% of spastic" is impossible with n=14, and "46.7% of normal" is impossible with n=25 (:98).
- arxiv_1811.11101: "4 other groups" by severity (:75), but Table 2 shows only 3 severity labels.

Only L02 (35 vs 34) and R02 (already accepts 88.6 or 88.7) are affected.

**Notes and how_found.** These are accurate apart from L05, U01 and L04 above. N04's second quote stops at "dysarthric" because of a page break; this is cosmetic.

## Steps 2a–2e

- **2a OK.** The six doc_ids match Victor's `sources_sample.csv` exactly. All six texts are byte-identical to `ner_assignment1/texts` (cmp and sha256). Victor's recorded n_chars and n_words match our copies exactly. I could not read his copies under `/N/project/CoRSAL/L665_Assignment2_work/` (permission denied), so a direct comparison is not verified.
- **2b PROBLEM (`check_candidates.py`).**
  - **Quote matching is sound.** It ignores whitespace differences but needs exact case and punctuation. It could falsely report "found" only in edge cases: an empty quote matches at line 1, and a very short quote can match inside a word. It records only the first occurrence, but all current quotes are unique.
  - **Heading detection is buggy.**
    - Numbered subsections such as "2.1." and "4.4." are never detected, because the regex can't handle "N.M.".
    - Uppercase "TABLE I:" is not excluded.
    - Many short lines are wrongly taken as headings: "D", "TD", "CP", "Speaker level", "Word level", "For reprints contact…", "Our aims of the study were", "Mean pause duration, ms (SD)", "Paper accepted on Interspeech 2019", HAL/DOI/date lines, and the "Spastic/Ataxic dysarthria - F0 …" list items.
    - "D. Experimental setup" sits at the end of a paragraph line, so it is never seen.
  - **The search can miss hits.**
    - Whole-word matching misses inflections unless the term ends in `*`: "MFCC" misses "MFCCs", "cause" misses "causes", "drug" misses "drugs".
    - Searching line by line misses phrases broken across lines, e.g. 1506.02170:33/35 "using UA" / "speech database".
    - The leading-space term " CP" only matches after a word character, so it misses "(CP)", ", CP" and CP at the start of a line.
  - **The candidates.md counts are inflated.** It says "N matching lines" but counts matches, including double counts from terms that are identical when case is ignored ("UASpeech" and "UASPEECH").

    | Question | Reported "matching lines" | Distinct lines |
    |---|---|---|
    | L01 | 12 | 9 |
    | L04 | 30 | 22 |
    | L06 | 61 | 32 |
    | U04 | 8 | 4 |

- **2c PROBLEM (`benchmark_motivation.md`).**
  - **Correct:**
    - The quiz figures match `qa_results.md`: 12/14; 5 correct with 8 abstentions; 2 correct with 10 abstentions. The sources (Quizlet, CETP, Praxis) match too.
    - The Assignment 1 corpus has 378 papers, 1989–2026, median year 2024.0.
    - Every triple has a doc_id and an evidence string, though some evidence strings are fragments.
  - **Overstated:** "the graph systems abstained instead of inventing answers" (lines 28–29). There were 3 wrong non-abstaining graph answers: spaCy q07, LLM q03 and LLM q07. Victor's own `qa_results.md` says the LLM graph "invented" the q03 answer.
  - **No longer fits the six-paper decision:**
    - Line 8 says the papers are "on dysarthria associated with cerebral palsy"; only 1 of the 6 is about CP.
    - Line 10 mentions "evidence … for a treatment"; no paper evaluates a treatment.
    - Lines 17–19 make a recency argument and use a "this year" example; the papers are from 2015–2021 and are likely in the model's pretraining data.
    - Line 22 uses an AAC example; AAC has 0 hits in the six texts.
    - Lines 23–26 talk about aggregation across "many papers" and use a CP-assessment example; only CSIM in one paper fits.
- **2d PROBLEM.** All six papers are non-CC-BY, not four:

  | Paper | License |
  |---|---|
  | arxiv_1506.02170, arxiv_1811.11101, arxiv_1907.04743 | arXiv nonexclusive-distrib 1.0 |
  | pubmed_33190131 | publisher copyright |
  | pubmed_29184336 | CC BY-NC-SA (the text itself says 3.0, :30) |
  | pubmed_32604092 | CC BY-NC (the paper the drafter's count missed) |

  Victor's CSV marks four of them "do not redistribute". So the full texts in `benchmark/texts/` must not be published; I did not check whether the repo is public.
- **2e OK.** `qa_results.csv` stores only a count (3) of retrieved triples. I re-ran Victor's `retrieve()` over origin/main `llm_triples.jsonl` and got exactly 3 triples. The top one, (mPASS platform, applied_to, Amyotrophic Lateral Sclerosis), has as evidence pubmed_33190131:45: "A preliminary study involving five persons with Amyotrophic Lateral Sclerosis (pALS) with moderate mixed dysarthria…". In that paper the sentence cites earlier work [17]. This assumes the committed triples file is the one used at run time.

## Fully correct questions

Q01, Q04, Q05, Q07, Q10, Q11, Q12, Q13, Q14, Q15, L01, L03, L06, L07, L08, L09, M01, M04, N01, N03, N04, N05, N06, N07, R01, R02, R04, R05, R06, U02, U03, U04, U05, U06, U07.

Some of these still carry the shared metadata issues above (section labels or relation labels); their answers and evidence are right. For the not-in-corpus questions I also searched with my own synonyms (pretrain, fine-tun, self-supervis, loud, therap, treatment, intervention, corpus, error, scale, speech scale, language, medic, dopa, botul, surgery, deep brain) and found no answers.

---

## Changes made in response

Applied by Claude Code on 2026-12-02. The question edits are in `apply_review_fixes.py`, so they
can be re-traced. The pre-fix drafts are kept in `logs/draft_questions.before_review_fixes.json`.

**Questions**

| Finding | Change |
| --- | --- |
| L04 incomplete | Added *hereditary ataxia* and *lower motor neuron (LMN) paralysis* with their "due to" quotes. Replaced the CP prevalence quote with the title "… Dysarthria due to Cerebral Palsy". Wrote an inclusion rule: brain injuries and parkinsonism are acceptable but not required; motor neuron diseases are not acceptable. Search terms are now `caus*`, "due to" and "seen in". |
| Q02 ambiguous | The question now asks for Thoppil et al.'s *own* analysis. The note explains the cited "pitch break" statement. |
| M02 ambiguous, not multi-hop | The question no longer names the CP type: the system has to find the type with one child (ataxic) first. The answer is restricted to the study's own finding (pitch break, 6 of 7 cases), with an added quote. The note lists the answers that are not correct. |
| Q03 | The gold answer is "formant range" only. The note mentions the F2/F1 range and speech duration. |
| Q08 | The question now asks what optimization was added to the baseline. The note covers the paper's varying names for the optimized parameters. |
| Q09 | The answer no longer says "12-coefficient". The note records the paper's arithmetic error. |
| L02 | Added quotes for 70 subjects, 35 enrolled, the Italian language, and the exclusion of participant #5. The answer is simplified per paper and says "35 recorded, 34 analysed". |
| L05 | The search term is now `MFCC*`, so the Millet & Zeghidour lines (17, 77) are among the hits. |
| R03 duplicate of Q12 | Replaced by a different number: the LLD baseline's test UAR (65.5 ± 3.6%, rounded to 66% in the text). |
| N02 | The answer is now "yes, as a group", noting CP7 as the exception, with an added quote. It was relabelled as a single fact (new id **Q16**). |
| U01 note | The note now reads "None of the six papers mentions these models"; more search terms were added. |
| Q06 | The answer accepts the system level or the acoustic-model detail (a single HMM with three states), with an added quote. |
| M03, M04 | Kept. The notes now say they are chains within one paper. |
| Q13 | The note adds that the model is better only at word level (all three systems reach 0.929 at speaker level). |

**Relation labels.** The labels from Shintaro's Assignment 2 schema were removed. Each question
now carries `graph_relation`: the relation in Victor's schema (has_feature, measures, treats,
evaluated_on, applied_to) that a graph would need to answer it, or none. Only 10 of the 48 drafts
fell inside that schema, so **four questions inside it were added**: Q17 (extrapyramidal →
monotonicity), L10 (hyperkinetic dysarthria features), L11 (Robertson Dysarthria Profile
categories), and L12 (papers that build ASR for dysarthric speech). There are now 52 questions,
14 of them inside Victor's schema.

**Checker script.**
- Section labels come from a hand-made list of each paper's headings (`sections.json`). The script
  confirms that every listed heading occurs on its line, and all 95 do. The 15 wrong labels are
  corrected.
- The search runs over the whole text, so phrases broken across lines are found. Spaces in a term
  match any whitespace. Terms match whole words unless they end in `*`.
- Hits are counted as distinct lines.
- Quotes shorter than three words are rejected, and the number of times each quote occurs is
  recorded.

Result: **52 questions, 89 quotes, 0 problems.**

**Other steps.**
- License statement: corrected for the user, and the README's corpus table lists all six licenses.
  The texts in `benchmark/texts/` must not be pushed to the public team repo.
- Motivation section: rewritten to fit the six-paper corpus. The abstention claim now says the
  graphs still gave three wrong answers (spaCy q07, LLM q03 and q07). The CP-only framing, the
  treatment and AAC examples, and the recency argument are no longer presented as something this
  experiment tests. See `../benchmark_motivation.md`.
- Paper inconsistencies: the README now includes the reviewer's reading of 98.28 vs 98.03 (with vs.
  without the genetic algorithm) and the newly found inconsistencies.
