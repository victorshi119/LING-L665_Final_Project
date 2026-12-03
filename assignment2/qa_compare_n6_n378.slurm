#!/bin/bash
# External-exam QA: text_closed vs graph_*_n6 vs graph_*_n378
# HTTPS client to REALLMS; no GPU needed.
#SBATCH --job-name=l665_qa_compare
#SBATCH --output=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_qa_compare.%j.out
#SBATCH --error=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_qa_compare.%j.err
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --ntasks=1
#SBATCH --partition=general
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
/N/project/CoRSAL/L665_Assignment2_work/venv/bin/python scripts/run_qa_eval.py \
  --mode compare \
  --out-prefix qa_compare_n6_n378
echo "QA compare done"
