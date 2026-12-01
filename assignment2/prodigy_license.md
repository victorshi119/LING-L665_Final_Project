# Prodigy and Ellf

Prodigy is commercial and is not on the public Python package index. The Assignment 2 zip does not depend on it. We asked Explosion for an academic license. They did not send a license key.

## What Explosion replied

Ines at Explosion wrote back and suggested Ellf instead of a separate Prodigy install. Ellf includes Prodigy. A single account is free. Their note says a coding agent can set it up, the job can run on the university cluster under our control, and results can be shared from there.

- Ellf: https://ellf.ai
- Ellf with Prodigy: https://ellf.ai/prodigy

Ellf's own page says annotation runs on a private cluster you host, and that code and data do not have to leave that cluster. The free Solo plan is one person and one cluster. It cannot invite other users. A team plan is priced per developer, with annotator accounts on the paid Professional plan. Shintaro would need that paid plan, or his own free Solo account, to use the interface himself.

We have not created the Ellf account yet, and Prodigy is not installed on BigRed200.

## What we asked

The request went to `contact@explosion.ai` from an IU address, for a graduate-student research license. Explosion's page for that request is https://prodigy.ai/industries/research-education. The course example for correcting NER spans is still `code/NER/prodigy_active_learning/` in the L665 course repo.

## If they later send a Prodigy key

Keep the key out of GitHub and out of the submission zip. Install into a new environment under `/N/project/CoRSAL/L665_Assignment2_work/`, not into `/N/project/ontology_learning/L665/envs/spacy-ner`:

```bash
/N/soft/sles15sp6/python/gnu/3.12.11/bin/python3 -m venv /N/project/CoRSAL/L665_Assignment2_work/prodigy-venv
source /N/project/CoRSAL/L665_Assignment2_work/prodigy-venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "prodigy>=1.18,<2" spacy \
  --extra-index-url "https://YOUR-LICENSE-KEY@download.prodi.gy/index"
```

Replace `YOUR-LICENSE-KEY` with the key from the email. That key has not arrived. The paid personal Prodigy license, if we skip Ellf, is a one-time purchase from https://prodi.gy.
