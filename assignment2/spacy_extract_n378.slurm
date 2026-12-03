#!/bin/bash
# spaCy extraction on the N=378 graph split (excludes RAG holdouts).
#SBATCH --job-name=l665_spacy_n378
#SBATCH --output=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_spacy_n378.%j.out
#SBATCH --error=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_spacy_n378.%j.err
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --ntasks=1
#SBATCH --partition=gpu-interactive
#SBATCH --gres=gpu:1
#SBATCH -A r01360
set -euo pipefail
export PYTHONUNBUFFERED=1
export CUDA_VISIBLE_DEVICES=""
cd /N/project/CoRSAL/L665_Victor_Shintaro/code/assignment2
/N/project/CoRSAL/L665_Assignment2_work/venv/bin/python scripts/spacy_extract.py \
  --sources sources_expand_n378.csv \
  --text-dir /N/project/CoRSAL/L665_Assignment2_work/texts_expand \
  --tag n378 \
  --split graph \
  --resume
/N/project/CoRSAL/L665_Assignment2_work/venv/bin/python scripts/to_turtle.py --tag n378 --extractors spacy
echo "spaCy n378 done"
