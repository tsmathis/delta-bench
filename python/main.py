import sys

from deltalake import DeltaTable, QueryBuilder

"""
Tables:
    tasks
    tasks-1000-rg
    tasks-512
    tasks-512-1000-rg
    tasks-chemsys
    tasks-chemsys-1000-rg
    tasks-chemsys-512
    tasks-chemsys-512-1000-rg
    tasks-fp
    tasks-fp-1000-rg
    tasks-fp-512
    tasks-fp-512-1000-rg
"""

formula_pretty_query = """
    SELECT batch_id
         , completed_at
         , formula_pretty
         , input.hubbards
         , input.incar
         , input.is_hubbard
         , input.parameters
         , input.potcar_spec
         , input.structure
         , last_updated
         , orig_inputs
         , output.energy
         , output.energy_per_atom
         , output.structure
         , run_type
         , tags
         , task_id
         , transformations
    FROM   tasks 
    WHERE  formula_pretty='SiO2'
"""

chemsys_query = """
    SELECT input.hubbards
         , input.is_hubbard
         , input.parameters
         , input.potcar_spec
         , output.energy
         , output.structure
         , run_type
         , task_id
    FROM  tasks
    WHERE chemsys in ('O-Si', 'O', 'Si');
"""

batch_id_query = """
    SELECT * 
    FROM   tasks 
    WHERE  batch_id='gnome_r2scan_statics';
"""


def main(table_name: str, query_type: str, path: str):
    match query_type:
        case "FORMULA":
            query = formula_pretty_query
        case "CHEMSYS":
            query = chemsys_query
        case "BATCH":
            query = batch_id_query
        case _:
            raise Exception(f"No matching query for: {query_type}")

    match path:
        case "s3":
            tbl_path = f"s3a://materialsproject-deltalake/parsed/{table_name}/"
        case "local":
            tbl_path = f"/pscratch/sd/t/tsm/parsed-parquet-datasets/delta/{table_name}/"

    table = DeltaTable(
        tbl_path, storage_options={"AWS_SKIP_SIGNATURE": "true", "AWS_REGION": "us-east-1"}
    )
    result = QueryBuilder().register("tasks", table).execute(query).read_all()
    # print(result.num_rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
