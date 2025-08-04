use datafusion::error::Result;
use datafusion::prelude::*;
use deltalake::open_table_with_storage_options;
use deltalake::{
    datafusion::prelude::SessionContext,
    delta_datafusion::{DataFusionMixins, DeltaScanConfigBuilder, DeltaTableProvider},
};
use std::collections::HashMap;
use std::env::args;
use std::sync::Arc;

/*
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
*/

const FORMULA_PRETTY_QUERY: &str = r#"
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
    WHERE  formula_pretty='SiO2';
"#;

const CHEMSYS_QUERY: &str = r#"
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
"#;

const BATCH_ID_QUERY: &str = r#"
    SELECT * 
    FROM   tasks 
    WHERE  batch_id='gnome_r2scan_statics';
"#;

#[tokio::main(flavor = "multi_thread", worker_threads = 16)]
// #[tokio::main]
async fn main() -> Result<()> {
    let table_name = args().nth(1).expect("No table name provided");
    let query_type = args().nth(2).expect("No query type provided");
    let path = args().nth(3).expect("No table path provided");

    let query = match query_type.as_str() {
        "FORMULA" => FORMULA_PRETTY_QUERY,
        "CHEMSYS" => CHEMSYS_QUERY,
        "BATCH" => BATCH_ID_QUERY,
        v => panic!("no matching query for: {}", v),
    };

    let region = "us-east-1";
    let bucket_name = "materialsproject-deltalake";
    let config = SessionConfig::new().with_target_partitions(32);
    let ctx = SessionContext::new_with_config(config);
    // let ctx = SessionContext::new();

    let tbl_path = match path.as_str() {
        "s3" => format!("s3://{bucket_name}/parsed/{table_name}/"),
        "local" => format!("/pscratch/sd/t/tsm/parsed-parquet-datasets/delta/{table_name}/"),
        v => panic!("no matching path for : {}", v),
    };

    deltalake::aws::register_handlers(None);

    let delta_table = open_table_with_storage_options(
        tbl_path,
        HashMap::from([
            (String::from("AWS_REGION"), String::from(region)),
            (String::from("AWS_SKIP_SIGNATURE"), String::from("true")),
        ]),
    )
    .await?;

    let snapshot = delta_table.snapshot()?;
    let log_store = delta_table.log_store();

    let scan_config = DeltaScanConfigBuilder::default()
        .with_schema(snapshot.input_schema()?)
        .build(&snapshot)?;

    let provider = Arc::new(DeltaTableProvider::try_new(
        snapshot.clone(),
        log_store,
        scan_config,
    )?);

    ctx.register_table("tasks", provider)?;
    let df = ctx.sql(query).await?;
    // dbg!(df.count().await?);
    let _res = df.collect().await?;

    // for batch in _res {
    //     println!("{}", batch.num_rows())
    // }

    Ok(())
}
