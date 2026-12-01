Hey Shintaro, this is for the final project and the presentation, not Assignment 2. A2 is done. The zip is still `/N/project/CoRSAL/L665_Assignment2_submit/assignment2_submission.zip`, and the code is in https://github.com/victorshi119/LING-L665_Final_Project under `assignment2/`.

For the final project we started the evaluation track Damir talked about: human-made dysarthria quizzes with answer keys, outside the six papers. The draft is `evaluation/external_questions.csv`. Sources are Quizlet chapter 9, CETP practice items, one Praxis item, plus three Manipal prompts with no key yet.

I ran the 14 keyed questions on three systems with the same REALLMS model `qwen3.8-27b`:
- closed-book text (text-based, question only, not fine-tuned on our stuff): 12/14
- spaCy graph only: 5/14, abstained 8 times
- LLM graph only: 2/14, abstained 10 times

Abstained = answered `NOT_IN_GRAPH` instead of guessing. That is what we want when the graph does not have the textbook fact. Write-up is `final_project.md`, `evaluation/qa_plan.md`, and `evaluation/qa_results.md`.

Next steps for the final / presentation, if you want to split:
1. Open-book text baseline that retrieves from our papers only, same questions
2. Hand-score the three Manipal prompts together
3. Damir’s graph-embedding NER training code, if we want stronger spans
4. Ellf for Prodigy: Explosion said use https://ellf.ai/prodigy instead of a separate key. Free account is solo. We have not set it up.

Model and papers remain at `/N/project/CoRSAL/L665_Assignment2_work/`.
