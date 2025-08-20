#!/bin/bash
#SBATCH --qos=xfer
#SBATCH -C cron
#SBATCH --time=48:00:00
#SBATCH --job-name=bench-delta
#SBATCH --mail-user=tsm@lbl.gov
#SBATCH --mail-type=ALL
#SBATCH --mem=12GB


source python/.venv/bin/activate

hyperfine --export-json perlmutter-10k-rg.json 'uv run python/main.py tasks-fp-exp FORMULA' 
