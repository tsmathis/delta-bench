import sys
import logging

from deltalake import (
    BloomFilterProperties,
    ColumnProperties,
    DeltaTable,
    WriterProperties,
)

def main():
    bloom_col_props = ColumnProperties(
        dictionary_enabled=True, bloom_filter_properties=BloomFilterProperties(True)
    )

    form_zorder = ["formula_pretty", "batch_id", "chemsys"]
    writer_props = WriterProperties(
        compression="SNAPPY",
        max_row_group_size=1024,
        column_properties = {
            "formula_pretty": bloom_col_props,
            "chemsys": bloom_col_props,
        },
    )

    spill_size = 500 * 1024 * 1024 * 1024
    gb = 1024 * 1024 * 1024
    
    logger = logging.getLogger()
    logging.basicConfig(
        level=logging.INFO,
        stream=sys.stdout,
    )

    logging.info("Z ordering...")
    # tbl = DeltaTable("tasks-fp-1024-rg-bloom")
    tbl = DeltaTable("s3a://materialsproject-deltalake/parsed/tasks-fp-exp/")
    tbl.optimize.z_order(
        form_zorder,
        writer_properties=writer_props,
        target_size=gb,
        max_spill_size=spill_size,
    )
    logging.info("Finished Z ordering")
    logging.info("Vacuuming...")
    tbl.vacuum(retention_hours=0, enforce_retention_duration=False, dry_run=False)
    logging.info("Done")

if __name__ == "__main__":
    main()
