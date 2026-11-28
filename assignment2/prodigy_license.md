# Requesting a Prodigy research license

Prodigy is commercial. It is not on the public Python package index, and this account does not have a license key. The Assignment 2 zip does not depend on Prodigy.

Explosion's own page says researchers at a degree-granting university can apply for a free interim research license by email:

https://prodigy.ai/industries/research-education

The FAQ on that page, "Do you have special offers for researchers and universities?", says to email `contact@explosion.ai` and include your university details. Their support forum gives students the same instruction: https://support.prodi.gy/t/apply-for-a-free-educational-license/6415

Indiana University is a degree-granting university, so a graduate student can apply. The license is time-limited and issued to the person who applied. It is not granted automatically. Ask Damir as well, in case the course already has a class key. A class key would cover the team. A research license covers the applicant.

## What to send

Email `contact@explosion.ai` from your IU address.

Subject: Research license request, Indiana University graduate student

Include:

- Your name and IU email
- That you are a graduate student at Indiana University
- The course and instructor: LING-L665, Professor Damir Cavar
- The project: reviewing spaCy NER spans for cerebral-palsy dysarthria, correcting them in Prodigy, and saving the corrections back to a DocBin
- That the work stays on the university cluster

If there is no reply after about a week, send the same message again. They have missed requests before.

## After they approve it

The reply has a license key and a download link. Keep that email. Do not put the key in GitHub, in the submission zip, or in any file in this repo.

Install into a new virtual environment under `/N/project/CoRSAL/L665_Assignment2_work/`, not into the shared course environment `/N/project/ontology_learning/L665/envs/spacy-ner`:

```bash
/N/soft/sles15sp6/python/gnu/3.12.11/bin/python3 -m venv /N/project/CoRSAL/L665_Assignment2_work/prodigy-venv
source /N/project/CoRSAL/L665_Assignment2_work/prodigy-venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "prodigy>=1.18,<2" spacy \
  --extra-index-url "https://YOUR-LICENSE-KEY@download.prodi.gy/index"
```

Replace `YOUR-LICENSE-KEY` with the key from the email. The course workflow is `code/NER/prodigy_active_learning/` in the L665 course repo: convert a DocBin to Prodigy tasks, correct the spans, then write the corrections back to a DocBin.

If Explosion declines the request, the paid personal license is a one-time purchase from https://prodi.gy.
