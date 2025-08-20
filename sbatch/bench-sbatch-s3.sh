#!/bin/bash
#SBATCH -q regular
#SBATCH -C cpu
#SBATCH --nodes=1
#SBATCH --time=18:00:00
#SBATCH --job-name=bench-delta-s3
#SBATCH --mail-user=tsm@lbl.gov
#SBATCH --mail-type=ALL
#SBATCH --account=matgen


source python/.venv/bin/activate

srun -n 1 -c 256 --cpu_bind=cores hyperfine -i --export-json perlmutter-s3.json -L table tasks,tasks-1000-rg,tasks-512,tasks-512-1000-rg,tasks-chemsys,tasks-chemsys-1000-rg,tasks-chemsys-512,tasks-chemsys-512-1000-rg,tasks-fp,tasks-fp-1000-rg,tasks-fp-512,tasks-fp-512-1000-rg -L query FORMULA,CHEMSYS,BATCH 'rust/target/release/delta-rust {table} {query} s3' 'uv run python/main.py {table} {query} s3'
