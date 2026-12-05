#!/bin/bash
# Open-book text RAG: holdout (15) + graph docs (363)
#SBATCH --job-name=l665_text_rag
#SBATCH --output=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_text_rag.%j.out
#SBATCH --error=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_text_rag.%j.err
#SBATCH --time=03:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --ntasks=1
#SBATCH --partition=general
#SBATCH -A r01360
set -euo pipefail
export PYTHONUNBUFFERED=1
cd /N/project/CoRSAL/L665_Victor_Shintaro/code/assignment2/scripts
if [[ -f "$HOME/.reallms_secrets" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$HOME/.reallms_secrets"
  set +a
fi
/N/project/CoRSAL/L665_Assignment2_work/venv/bin/python run_text_rag.py --out-prefix text_rag_results
echo "text RAG done"
