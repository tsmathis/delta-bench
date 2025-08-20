#!/bin/bash

hyperfine --export-json ec2.json -L table tasks,tasks-1000-rg,tasks-512,tasks-512-1000-rg,tasks-chemsys,tasks-chemsys-1000-rg,tasks-chemsys-512,tasks-chemsys-512-1000-rg,tasks-fp,tasks-fp-1000-rg,tasks-fp-512,tasks-fp-512-1000-rg -L query FORMULA,CHEMSYS,BATCH 'cargo run --manifest-path=rust/Cargo.toml --release -- {table} {query}' 'uv run python/main.py {table} {query}' 
