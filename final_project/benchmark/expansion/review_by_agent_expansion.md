# Independent review of the 24 expansion questions

Reviewer: a separate Claude Code agent with a fresh context, which did not draft the questions. It
was asked to check E01-E24 of benchmark_v1.json against the full papers, search all 378 texts for
the corpus-wide list and not-in-corpus questions, and check the claims in sections 2.3 and 2.4 of
the report. It read files only and changed nothing. Date: 2026-12-04. The report is reproduced
unedited below. No fix has been applied yet (benchmark_v1.json is unchanged).

---

# Independent review of the 24 expansion questions (E01–E24)

Reviewer: a separate Claude Code agent that did not draft these questions. It read the files and
changed nothing; this report is the only file it wrote. Date: 2026-12-04. Scope: the 24 items in
`benchmark_v1.json` with source "expansion (full corpus)". It read all ten evidence papers in full,
searched all 378 texts in `ner_assignment1/texts/`, re-ran the recorded searches, read
`check_expansion.py`, and checked report sections 2.3 and 2.4.

---

**Summary:** 15 of the 24 questions have no problems. 9 have problems: 1 incomplete, 2 ambiguous and
6 minor. **No gold answer is plainly wrong.**

- **The most serious problem is E10 (incomplete).** The gold list of features linked to a genetic
  diagnosis is the abstract's list. The paper's Results also report expressive language impairment
  (OR 3.62, 95% CI 1.28–13.04). A system that reads the Results would list it, and the gold answer
  would count it as an extra item.
- **E07 and E11 are ambiguous.** In both, a fuller answer from the paper body is defensible: the 60%
  and 80% thresholds at ages 4 and 5 in E07, and the result after fine-tuning in E11.
- **Ten of the 16 single-paper questions (E04–E13) were drafted from the abstract alone.** This is
  where E07, E10 and E11 come from.

**What checks out:**

- All 29 quotes occur word for word, exactly once, at the recorded line.
- E17 is complete and correct. Only three papers mention the Viking Speech Scale, also under variant
  terms and the scale's level wording.
- None of the six not-in-corpus topics is discussed anywhere in the 378 texts. I searched with the
  recorded terms plus synonyms and abbreviations.
- E21 holds: no paper evaluates LSVT LOUD in its own study.
- The checker's recorded hits are identical to my re-run.

**In report sections 2.3–2.4:**

- The question counts are correct.
- "Every question about a specific paper names it by author and year" is true for all 24 E questions,
  but not for 37 of the 45 original questions.
- Two other sentences claim more than the files record (details below).

## Questions with problems

| id | severity | what is wrong | evidence | suggested fix |
|---|---|---|---|---|
| E10 | incomplete | The gold list is the abstract's list. Results also report expressive language impairment as linked to a genetic diagnosis, with a CI that excludes 1. The abstract and Conclusion leave it out, so the gold matches the authors' summary but not their results. Also, the first quote starts after "Delayed walking", so no quote supports the first item. | pubmed_41530369:104 "expressive language impairment (OR: 3.62, 95% CI: 1.28, 13.04)" | Add expressive language impairment, as accepted or required, with the :104 quote. Alternatively, restrict the question to "in the abstract". Start the first quote at "Delayed walking". The notes could list ADHD, which has the lowest odds (:104), next to ASD as a wrong answer. |
| E07 | ambiguous | The gold answer is "below 40% at 3 years" (abstract Conclusions). The Discussion extends this to a 40/60/80% guideline for ages 3/4/5. It also says any early indicator of SMI should trigger immediate assessment and intervention. An answer that adds the 4- and 5-year thresholds is defensible. | pubmed_36892950:187 "a general clinical guideline suggested by these results may be 40%, 60%, and 80% for ages 3, 4, and 5 years"; :195 "Early indicators of SMI should trigger immediate speech and language assessment and intervention." | Accept the 4- and 5-year thresholds as correct extras (say so in the notes), or ask "according to the abstract's conclusion". |
| E11 | ambiguous | "No" holds for frozen (not fine-tuned) models. But the same abstract says that after context-dependent LoRA fine-tuning, context helps on the hardest utterances (a gate gives about 10% relative WER reduction). The aggregate gain after fine-tuning is 0.8% and not significant. The question does not say "without fine-tuning". "Not off the shelf; after fine-tuning only on hard utterances" is therefore defensible, and more complete. | arxiv_2605.02782:15 "a difficulty-aware gate that applies clinical context only where it helps lowers WER by about 10% relative"; :105 "a modest 0.8% relative gain over audio-only that does not reach significance" | Add "frozen (not fine-tuned)" to the question, or extend the gold or notes with the fine-tuned result. |
| E05 | minor | The gold answer is correct, but the strongest evidence is not quoted: the authors did not analyse change in the clinical outcome measures. Children and parents also rated the therapy at least moderately effective. A system may take that as "yes, it improved". | pubmed_30705241:128 "we did not examine change using our clinical outcome measures"; :170 "deemed it at least moderately effective" | Add :128 as evidence. Say in the notes that :170/:357 are ratings of perceived effectiveness, not a measured intelligibility outcome. |
| E12 | minor | The question does not name the model. 0.066 and 52% are for Voxtral-Small-24B. The same recipe on Gemma-4-E2B reached 0.204 (from 0.302), so an answer that reports both is defensible. | arxiv_2605.02782:163 "Voxtral-Small reaches a WER of 0.066"; :107 "the context-dependent system evaluated with the full clinical profile also reaches 0.204" | Name Voxtral-Small-24B in the question or the answer. |
| E14 | minor (how_found) | how_found cites "sections 3.3 and 4.3", but the paper has no section 4.3. The line 142 quote is in 4.2.2. | arxiv_2406.08568:140 "4.2.2. Whisper model adaptation" | Change to "3.3 and 4.2.2". |
| E15 | minor (type label) | Weak multi-hop: Leung et al. alone answers both parts. TORGO is the only database Leung uses, and the speaker count comes from Leung. Hop 1 repeats Q10's quote and answer, and "ALS or CP" repeats M03. The answer is correct; Millet's Table 2 also lists 8 dysarthric and 7 control speakers. | arxiv_2406.08568:59; arxiv_1811.11101:84 (Table 2 speaker IDs) | Keep it, and note that it is weak multi-hop, as was done for M03/M04. Or make hop 2 need a fact only Millet reports. |
| E16 | minor (type label, relation) | Weak multi-hop: Long et al. alone answers both parts. The VSS is Long's only speech classification scale, and level IV is defined in Long. The relation `measures` covers only the scale. The meaning of level IV is outside the schema. Pennington's quote is a truncated table row. The same paper also uses the VSS level II–III wording, unnamed, as an inclusion criterion. | pubmed_35262181:51; pubmed_30705241:74 "'imprecise but usually understandable to unfamiliar listeners in context'" | Say in the notes that the question is weak multi-hop and that hop 2 is out of schema. :74 could be added as a second Pennington quote. |
| E21 | minor | The gold answer is correct: my searches found no study that evaluates LSVT LOUD itself (see below). (1) The EchoWear text says it was first published at Wireless Health 2015, although the manifest gives 2016. The corpus also has a second Dubey et al. 2016 paper (arxiv_1605.06238), so "EchoWear" is what identifies the paper. (2) The schema has no field for attribution, so `treats` only finds candidate papers. The LLM graph also holds a spurious triple, (LSVT Voice Rehabilitation, treats, PD), taken from a dataset name in arxiv_2503.04802. | arxiv_1612.07608:15 "In Proceedings of the conference on Wireless Health (WH 2015)" | Accept 2015 or 2016. In the notes, say that the own-study vs. cited distinction is out of schema. |

## Issues affecting many questions

**Drafting from the abstract.** how_found reads "Read the Abstract" for 10 of the 16 single-paper
questions (E04–E13). In three of them (E07, E10, E11) the body adds items or qualifications that the
gold answer does not accept. In E05 the best evidence is in the body (:128). Before scoring, the
Results and Discussion of these papers should be checked for anything a full-text system could
legitimately add.

**Weak multi-hop.** Both expansion multi-hop questions (E15, E16) name both papers, and each can be
answered from one paper. Together with M03 and M04 (already noted as chains within one paper), 4 of
the 6 multi-hop questions do not need a second document. This is a judgement about the type label.
The answers are right.

**Relation labels.** Every E label is one of the five schema predicates or null, and the predicates
fit the subject and object types in `schema.md`. I checked Victor's n378 triples. The LLM graph does
hold the triples these labels need:

- E13: (…, evaluated_on, SAP) from Moure et al.
- E14: (Whisper, evaluated_on, TORGO)
- E15: TORGO in both papers
- E17: (Viking Speech Scale, measures, speech…) in all three papers
- E21: LSVT treats-triples in four papers

The label covers only part of what the question asks in three cases: E15 (a number), E16 (a level
definition) and E21 (attribution). One distractor to note: the spaCy graph has (ASR, evaluated_on,
TORGO) from Moure et al., taken from a related-work sentence (arxiv_2605.02782:43). The gold answer
for E13 (SAP) is still right.

**Corpus-wide searches (items 3–4).** Searches ran over all 378 texts, case-insensitive. Synonyms
were matched over the whole text, so hits across line breaks count.

- **E17: complete and correct.** I searched for:
  - viking, VSS, "speech scale", "speech classif*", four-level, CFCS
  - the scale's level wording: "no understandable speech", "usually understandable to unfamiliar
    listeners", "not usually understandable"
  - Intelligibility in Context Scale, "speech impairment severity"

  Only pubmed_30705241, pubmed_33819974 and pubmed_35262181 use the VSS. The level wording also
  occurs only in these three papers: Pennington's inclusion criteria for levels II–III (:74), Long
  (:51), and Kaya Özçora for levels I and IV (:53). The other "speech scale" hits are a UPDRS speech
  item (arxiv_2601.21205) and BoDyS scales (pubmed_37099755).
- **E18 (selective dorsal rhizotomy): nothing in the corpus.** Also searched: SDR, "selective
  dorsal", dorsal, baclofen, intrathecal, neurosurg\*, orthopaedic surgery, "spasticity treatment",
  botulinum. The only related hits are spasticity drugs in ALS and hereditary spastic paraplegia
  papers.
- **E19 (acupuncture): nothing in the corpus.** Also searched: acupoint, electroacupuncture,
  moxibustion, traditional Chinese, TCM, "Chinese medicine", needling, scalp, herbal. The nearest
  paper is pubmed_37365796: Liuzijue Qigong, "a traditional Chinese method of breath training", added
  to speech therapy for post-stroke dysarthria. It is not acupuncture, so the gold answer holds. It is
  a likely distractor; add it to the notes.
- **E20 (stem cells): nothing in the corpus.** Also searched: mesenchymal, cord blood, umbilical,
  cell therap\*, cell transplant\*, MSC, autologous, progenitor, regenerative. The cord-blood hits
  are about cord-blood gas analysis at birth (arxiv_1910.01524, arxiv_2410.09635).
- **E22 (hyperbaric oxygen): nothing in the corpus.** Also searched: HBO/HBOT, oxygen, pressurised,
  chamber. The hits are physiology and monitoring only.
- **E23 (Friedreich's ataxia): nothing in the corpus.** Also searched: Friedrich (all hits are the
  Friedrich-Alexander-Universität affiliation), Freidreich, FRDA, frataxin, FXN, spinocerebellar,
  SCA, hereditary/inherited/degenerative/cerebellar ataxia, FA. The nearest papers:
  - pubmed_36358397 studies spinocerebellar ataxia.
  - pubmed_36672094, arxiv_2203.10054 and arxiv_1911.11360 include cerebellar-ataxia groups whose
    cause is not given.
  - pubmed_32604092:43 cites a study of "10 adults with dysarthria due to hereditary ataxia".

  None of them names Friedreich's ataxia. The existing note covers this.
- **E24 (constraint-induced therapy): nothing in the corpus.** Also searched: CIMT/CILT/CIAT/mCIMT,
  forced use, ILAT. "constraint" alone matches 105 papers; I read every hit that occurs in a
  therapy context, and none is about a therapy.
- **E21 (LSVT LOUD): the gold answer holds.** Also searched: Silverman (the one extra hit is
  "Ramsay and Silverman", a statistics reference, in arxiv_1504.08164), LOUD, Think Loud, SPEAK OUT,
  voice treatment, intensive voice, loudness treatment/therapy, SpeechVive, vocal intensity. No
  paper evaluates LSVT LOUD in its own study. pubmed_37365796 measures loudness after Qigong plus
  speech therapy, which is not LSVT. pubmed_38356848:92 cites unnamed "loudness based group therapy"
  from a systematic review. The four LSVT papers named in the notes, and their authors, are as
  stated.

**Checker script (`check_expansion.py`) and recorded hits.**

- **The recorded hits are correct.** I re-ran every search term. The hit lines are identical: 56 for
  E17, 5 for E21, 0 for the others. Searching whole texts instead of lines gives the same paper sets.
- **All 29 quotes verify.** Each occurs exactly once, case-sensitive, at the recorded line, within a
  single line. The frozen `benchmark_v1.json` items match `draft_questions_expansion.json` and
  `expansion_candidates.json` in every field I compared: question, answer, type, relation, terms,
  notes, how_found and evidence lines.
- **The docstring says "same rules as ../check_candidates.py", but the rules differ:**
  - The search runs line by line, so a space in a multi-word term ("dorsal root", "stem cell\*",
    "Lee Silverman", "oxygen therap\*", "constraint induced") cannot match across a line break.
    `check_candidates.py` was fixed to search whole texts after the first review.
  - There is no minimum quote length.

  Neither difference changes a result today.
- **Prefix terms start with `\b`,** so `acupunct*` cannot match "electroacupuncture". The recorded
  term lists also lack some obvious abbreviations: SDR for E18, MSC and cord blood for E20. My
  searches with these found nothing relevant.
- **The README's notes on dropped topics are confirmed:** music therapy 0 papers; singing 8; Duchenne
  0; muscular dystrophy 9.

**Report sections 2.3 and 2.4 (item 5).**

- **True:** 69 questions; 22 single fact, 6 list from one paper, 11 qualifier, 10 numbers, 6
  multi-hop, 8 list across papers, 6 not in corpus.
- **True:** "exactly three papers in the corpus use the Viking Speech Scale".
- **True:** "Not-in-corpus questions are about topics that match nothing in the 378 texts".
- **Overstated:** "For every answer we recorded the paper, the line, the exact supporting
  sentence…".
  - The six NOT_IN_CORPUS items have no evidence; by design they record search terms instead.
  - Several quotes are fragments or table rows, not sentences: E03 (second quote), E09, E10, E12,
    E13, and Pennington's table row in E16/E17.
- **Overstated:** "We searched all 378 texts for the terms behind every question".
  - Corpus-wide searches are recorded only for E17–E24, and for the retired U questions in
    `apply_n378_fixes.py`.
  - No search terms are recorded for E01–E16 or for the original single-paper questions.
  - For questions that name their paper this matters little, but the sentence claims more than is
    documented.
- **"Every question about a specific paper names it by author and year": true for the E set only.**
  - It holds for all 16 single-paper E questions; E15 and E16 name both papers with years.
  - It is false for 37 of the 45 original questions, which give no year. Examples: Q02 "Thoppil et
    al.'s own acoustic analysis"; Q04, Q05 and R02 identify the paper only by "the mPASS platform".
  - The report's own example ("In Thoppil et al.'s analysis…") has no year.
  - The author names are unique among first authors, with one exception, Korzekwa. His 2022
    dissertation (arxiv_2209.06265, graph split) repeats the 2019 dysarthria experiments with the
    same numbers (e.g. 0.853 vs 0.820). The answers to Q13–Q15, N06, N07 and R04 still hold, but a
    system could cite the dissertation. This is outside the 24 questions; it is worth a note.
- **Section 2.5** says the expansion questions "were not reviewed by the agent". This will need
  updating after this review.

**Extraction notes (no effect on the answers).** The text of Long et al. (pubmed_35262181) has no
abstract and starts mid-introduction (:33). Pennington's Table 1 VSS row lost one group's value
(:179), as the notes already say.

## Questions checked and found fine

- **E01:** level IV; the model gives p=0.62 and 17 of the 28 children who returned stayed at IV (:160).
- **E02:** 65 decreases, 10 increases and 152 no change, out of 227 (:123). One possible distractor
  for the notes is :168, "none of the children … had a final VSS level that was higher than their
  first rating". That compares first and last ratings, not age-to-age changes.
- **E03:** 101 children and 328 visits; Table 2 agrees.
- **E04:** focus and frequency are also confirmed in the body (:80).
- **E06:** medians 2 and 4; ranges 1–4 (:67).
- **E08:** ROC-AUC .68–.71 (:137).
- **E09:** 44/153 (:61).
- **E13:** SAP is the only dataset used (:153).
- **E17:** the list is complete. The parenthetical "to describe participants" could add that
  Pennington also used the VSS level wording for inclusion (:74).
- **E18, E19, E20, E22, E23, E24:** nothing in the corpus, confirmed with synonyms. For E19, consider
  naming pubmed_37365796 (Qigong) in the notes as a distractor.

All ten evidence papers are in the graph split; none is in the RAG holdout.
