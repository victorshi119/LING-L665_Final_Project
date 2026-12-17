#!/bin/bash
# Literature-graph benchmark on entity-normalized n378 graphs (graph arms only)
#SBATCH --job-name=l665_bench_norm
#SBATCH --output=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_benchmark_norm.%j.out
#SBATCH --error=/N/project/CoRSAL/L665_Victor_Shintaro/logs/a2_benchmark_norm.%j.err
#SBATCH --time=03:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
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
/N/project/CoRSAL/L665_Assignment2_work/venv/bin/python run_benchmark.py \
  --tag n378_norm \
  --systems graph_spacy graph_llm \
  --out-prefix benchmark_results_norm
echo "normalized benchmark done"
