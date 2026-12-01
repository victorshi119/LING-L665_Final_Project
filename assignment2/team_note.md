Hey Shintaro, quick update on 665.

Assignment 2 is still in https://github.com/victorshi119/LING-L665_Final_Project under `assignment2/`. The Canvas zip is `/N/project/CoRSAL/L665_Assignment2_submit/assignment2_submission.zip`. Model and paper texts stay on BigRed200 at `/N/project/CoRSAL/L665_Assignment2_work/`.

We found public dysarthria quizzes with answer keys (Quizlet chapter 9, CETP practice items, one Praxis item) and drafted 17 questions in `evaluation/external_questions.csv`. The six papers are training only. The test questions are outside them.

I ran the 14 items that already have a published key on three systems with the same REALLMS model `qwen3.8-27b`:

- closed-book text (question only): 12/14
- spaCy graph only: 5/14, abstained 8 times
- LLM graph only: 2/14, abstained 10 times

Abstained means the system said `NOT_IN_GRAPH` instead of guessing. That is what we want when the graph does not contain the textbook fact. Details are in `evaluation/qa_results.md` and `evaluation/qa_plan.md`.

Explosion wrote back about Prodigy. They did not send a key. They said to use Ellf instead, which includes Prodigy: https://ellf.ai/prodigy. One free account is solo. We have not set that up yet. Notes are in `prodigy_license.md`.

Still open if you want to pick one up: score the three Manipal exam prompts by hand, try an open-book text baseline that retrieves from the six papers only, or look at Damir’s graph-embedding NER code. Say if you want to split any of that.
