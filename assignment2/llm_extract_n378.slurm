#!/bin/bash
# Resumable LLM extraction on the N=378 graph split via REALLMS HTTPS.
# Uses the gpu partition (MaxTime 2 days). 16h should cover the remaining docs;
# --resume skips finished checkpoints if we need another pass.
#SBATCH --job-name=l665_llm_n378
#SBATCH --output=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_llm_n378.%j.out
#SBATCH --error=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_llm_n378.%j.err
#SBATCH --time=16:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --ntasks=1
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH -A r01360
set -euo pipefail
export PYTHONUNBUFFERED=1
cd /N/project/CoRSAL/L665_Victor_Shintaro/code/assignment2
if [[ -f "$HOME/.reallms_secrets" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$HOME/.reallms_secrets"
  set +a
fi
if [[ -z "${REALLMS_API_KEY:-}" ]]; then
  echo "REALLMS_API_KEY is not set" >&2
  exit 1
fi
/N/project/CoRSAL/L665_Assignment2_work/venv/bin/python scripts/llm_extract.py \
  --sources sources_expand_n378.csv \
  --text-dir /N/project/CoRSAL/L665_Assignment2_work/texts_expand \
  --tag n378 \
  --split graph \
  --resume
/N/project/CoRSAL/L665_Assignment2_work/venv/bin/python scripts/to_turtle.py --tag n378 --extractors llm
echo "LLM n378 pass finished (may need another sbatch if docs remain)"
