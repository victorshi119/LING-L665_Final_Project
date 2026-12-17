# Example triples for the paper

Pulled from `llm_triples_n378_norm.jsonl` after glossary + hand-cluster normalization.

## A. Schema exemplars (one per predicate)

### has_feature

```
T1. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) excess and equal stress
   polarity=positive; modality=none; doc=arxiv_2501.15858
   evidence: "dysarthria-related symptoms of producing equal and even stress/duration of syllables in ataxic dysarthria"
```
### measures

```
T2. (ASSESSMENT) Viking Speech Scale --measures--> (SPEECH_FEATURE) speech intelligibility
   polarity=positive; modality=none; doc=pubmed_35262181
   evidence: "the specific range of intelligibility values encompassed within each VSS level"
```
### treats

```
T3. (TREATMENT) speech therapy --treats--> (DISORDER) dysarthria
   polarity=positive; modality=none; doc=arxiv_1807.10948
   evidence: "a serious game employing ASR is being developed to provide additional speech therapy to dysarthric patients"
```
### evaluated_on

```
T4. (SPEECH_TECH) DNN-HMM ASR --evaluated_on--> (DATASET) TORGO
   polarity=positive; modality=none; doc=arxiv_2201.11571
   evidence: "Experiments are carried out using the proposed approach on the TORGO dataset"
```
### applied_to

```
T5. (SPEECH_TECH) Automatic Speech Recognition (ASR) --applied_to--> (DISORDER) dysarthria
   polarity=positive; modality=none; doc=arxiv_1506.02170
   evidence: "Assistive technology like Automatic Speech Recognition (ASR) helps in recognition and synthesis of unintelligible speech into intelligible form."
```
## B. Hedged statement

```
(TREATMENT) video game-based therapy --treats--> (DISORDER) hemiplegia
   polarity=positive; modality=may; doc=arxiv_1504.08164
   evidence: "It implies that the video game-based therapy may have significant effect on children with hemiplegia aging from 6 to 9 years old"
```
## B2. Negated / poor-performance statement

```
(SPEECH_TECH) automatic speech recognition --applied_to--> (DISORDER) dysarthria
   polarity=negative; modality=none; doc=arxiv_2106.08427
   evidence: "standard ASR systems perform poorly on atypical speech"
```
## C. Normalization before → after

| Type | Raw | Canonical | Count |
| --- | --- | --- | ---: |
| DISORDER | ALS | amyotrophic lateral sclerosis | 272 |
| SPEECH_FEATURE | intelligibility | speech intelligibility | 209 |
| DISORDER | PD | Parkinson's disease | 140 |
| DATASET | UA-Speech | UASpeech | 129 |
| SPEECH_TECH | ASR | automatic speech recognition | 91 |
| DATASET | SAP | Speech Accessibility Project | 46 |
| SPEECH_FEATURE | naturalness | speech naturalness | 45 |
| SPEECH_FEATURE | imprecise articulation | imprecise consonants | 40 |
| DISORDER | CP | cerebral palsy | 32 |
| DATASET | UA Speech | UASpeech | 27 |

## D. spaCy vs LLM — ataxic dysarthria `has_feature`

### spaCy
```
T1. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) speech intelligibility
   polarity=positive; modality=may; doc=arxiv_2501.15858
   evidence: "Given these typological differences, dysarthria-related symptoms of producing equal and even stress/duration of syllables in ataxic dysarthria may have a greater impact on English than Spanish intelligibility."
T2. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) monopitch
   polarity=positive; modality=none; doc=arxiv_2604.10123
   evidence: "The current 9 phonological features (5 consonant, 4 vowel) capture segmental articulatory dimensions but are blind to prosodic characteristics, monopitch, monoloudness, imprecise rhythm, and abnormal stress patterns, which are often the earliest and most clinically salient markers of hypokinetic dys"
T3. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) monoloudness
   polarity=positive; modality=none; doc=arxiv_2604.10123
   evidence: "The current 9 phonological features (5 consonant, 4 vowel) capture segmental articulatory dimensions but are blind to prosodic characteristics, monopitch, monoloudness, imprecise rhythm, and abnormal stress patterns, which are often the earliest and most clinically salient markers of hypokinetic dys"
T4. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) phonation
   polarity=positive; modality=none; doc=pubmed_29184336
   evidence: "Ataxic dysarthria which affects respiration, phonation, resonance, and articulation tend to place the same excessive stress on all syllables 2."
T5. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) articulation
   polarity=positive; modality=none; doc=pubmed_29184336
   evidence: "Ataxic dysarthria which affects respiration, phonation, resonance, and articulation tend to place the same excessive stress on all syllables 2."
```

### LLM
```
T1. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) Distorted vowels
   polarity=positive; modality=none; doc=arxiv_2103.06157
   evidence: "the degree of distortion of a vowel ("vowel distortion") becomes more profound as dysarthria progresses from mild to severe in case of Ataxic and Hyperkinetic dysarthria"
T2. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) monostress phoneme prolongation
   polarity=positive; modality=none; doc=arxiv_2412.12111
   evidence: "Monostress phoneme prolongation, slow speech rate"
T3. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) speech rate
   polarity=positive; modality=none; doc=arxiv_2412.12111
   evidence: "Monostress phoneme prolongation, slow speech rate"
T4. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) slurred speech
   polarity=positive; modality=none; doc=arxiv_2501.14994
   evidence: "Ataxic dysarthria, on the other hand, is characterized by incoordination of the speech muscles, resulting in slurred, irregular, and imprecise speech with disrupted timing and rhythm"
T5. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) irregular speech
   polarity=positive; modality=none; doc=arxiv_2501.14994
   evidence: "Ataxic dysarthria, on the other hand, is characterized by incoordination of the speech muscles, resulting in slurred, irregular, and imprecise speech with disrupted timing and rhythm"
T6. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) imprecise speech
   polarity=positive; modality=none; doc=arxiv_2501.14994
   evidence: "Ataxic dysarthria, on the other hand, is characterized by incoordination of the speech muscles, resulting in slurred, irregular, and imprecise speech with disrupted timing and rhythm"
T7. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) disrupted timing
   polarity=positive; modality=none; doc=arxiv_2501.14994
   evidence: "Ataxic dysarthria, on the other hand, is characterized by incoordination of the speech muscles, resulting in slurred, irregular, and imprecise speech with disrupted timing and rhythm"
T8. (DISORDER) ataxic dysarthria --has_feature--> (SPEECH_FEATURE) disrupted rhythm
   polarity=positive; modality=none; doc=arxiv_2501.14994
   evidence: "Ataxic dysarthria, on the other hand, is characterized by incoordination of the speech muscles, resulting in slurred, irregular, and imprecise speech with disrupted timing and rhythm"
```
