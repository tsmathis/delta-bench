#!/bin/bash
#SBATCH -q regular
#SBATCH -C cpu
#SBATCH --nodes=1
#SBATCH --time=18:00:00
#SBATCH --job-name=bench-delta-local
#SBATCH --mail-user=tsm@lbl.gov
#SBATCH --mail-type=ALL
#SBATCH --account=matgen


source python/.venv/bin/activate

srun -n 1 -c 256 --cpu_bind=cores hyperfine --warmup 5 --export-json perlmutter-local.json -L table tasks,tasks-1024-rg,tasks-2048-rg,tasks-10240-rg,tasks-512,tasks-512-1024-rg,tasks-512-2048-rg,tasks-512-10240-rg,tasks-chemsys,tasks-chemsys-1024-rg,tasks-chemsys-2048-rg,tasks-chemsys-10240-rg,tasks-chemsys-512,tasks-chemsys-512-1024-rg,tasks-chemsys-512-2048-rg,tasks-chemsys-512-10240-rg,tasks-fp,tasks-fp-1024-rg,tasks-fp-2048-rg,tasks-fp-10240-rg,tasks-fp-512,tasks-fp-512-1024-rg,tasks-fp-512-2048-rg,tasks-fp-512-10240-rg -L query FORMULA,CHEMSYS,BATCH 'rust/target/release/delta-rust {table} {query} local' 'uv run python/main.py {table} {query} local'
