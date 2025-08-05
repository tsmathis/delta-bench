import sys
import logging

from deltalake import (
    BloomFilterProperties,
    ColumnProperties,
    DeltaTable,
    WriterProperties,
)

def main(work):
    bloom_col_props = ColumnProperties(
        dictionary_enabled=True, bloom_filter_properties=BloomFilterProperties(True)
    )

    batch_zorder = ["batch_id", "chemsys", "formula_pretty"]
    form_zorder = ["formula_pretty", "batch_id", "chemsys"]
    chemsys_zorder = ["chemsys", "batch_id", "formula_pretty"]
    base_writer_props = WriterProperties(compression="SNAPPY")
    writer_props_1k = WriterProperties(compression="SNAPPY", max_row_group_size=1024)
    writer_props_2k = WriterProperties(compression="SNAPPY", max_row_group_size=2048)
    writer_props_10k = WriterProperties(compression="SNAPPY", max_row_group_size=10240)

    spill_size = 500 * 1024 * 1024 * 1024
    mb = 512 * 1024 * 1024
    gb = 1024 * 1024 * 1024

    table_configs_base_gb = [
        ("tasks-1024-rg", batch_zorder, writer_props_1k, gb),
        ("tasks-10240-rg", batch_zorder, writer_props_10k, gb),
        ("tasks-2048-rg", batch_zorder, writer_props_2k, gb),
    ]

    table_configs_base_512 = [
        ("tasks-512", batch_zorder, base_writer_props, mb),
        ("tasks-512-1024-rg", batch_zorder, writer_props_1k, mb),
        ("tasks-512-10240-rg", batch_zorder, writer_props_10k, mb),
        ("tasks-512-2048-rg", batch_zorder, writer_props_2k, mb),
    ]

    table_configs_chemsys_gb = [
        ("tasks-chemsys", chemsys_zorder, base_writer_props, gb),
        ("tasks-chemsys-1024-rg", chemsys_zorder, writer_props_1k, gb),
        ("tasks-chemsys-10240-rg", chemsys_zorder, writer_props_10k, gb),
        ("tasks-chemsys-2048-rg", chemsys_zorder, writer_props_2k, gb),
    ]

    table_configs_chemsys_512 = [
        ("tasks-chemsys-512", chemsys_zorder, base_writer_props, mb),
        ("tasks-chemsys-512-1024-rg", chemsys_zorder, writer_props_1k, mb),
        ("tasks-chemsys-512-10240-rg", chemsys_zorder, writer_props_10k, mb),
        ("tasks-chemsys-512-2048-rg", chemsys_zorder, writer_props_2k, mb),
    ]

    table_configs_fp_gb = [
        ("tasks-fp", form_zorder, base_writer_props, gb),
        ("tasks-fp-1024-rg", form_zorder, writer_props_1k, gb),
        ("tasks-fp-10240-rg", form_zorder, writer_props_10k, gb),
        ("tasks-fp-2048-rg", form_zorder, writer_props_2k, gb),
    ]

    table_configs_fp_512 = [
        ("tasks-fp-512", form_zorder, base_writer_props, mb),
        ("tasks-fp-512-1024-rg", form_zorder, writer_props_1k, mb),
        ("tasks-fp-512-10240-rg", form_zorder, writer_props_10k, mb),
        ("tasks-fp-512-2048-rg", form_zorder, writer_props_2k, mb),
    ]

    logging.basicConfig(filename=f"delta_zorder_{work}.log", level=logging.INFO)

    match work:
        case "base-gb":
            conf_table = table_configs_base_gb
        case "base-512":
            conf_table = table_configs_base_512
        case "chemsys-gb":
            conf_table = table_configs_chemsys_gb
        case "chemsys-512":
            conf_table = table_configs_chemsys_512
        case "fp-gb":
            conf_table = table_configs_fp_gb
        case "fp-512":
            conf_table = table_configs_fp_512
        case _:
            raise Exception(f"No conf for: {_}")

    for conf in conf_table:
        logging.info(f"Z ordering: {conf[0]}")
        tbl = DeltaTable(conf[0])
        tbl.optimize.z_order(
            conf[1],
            writer_properties=conf[2],
            target_size=conf[3],
            max_spill_size=spill_size,
        )
        logging.info(f"Finished Z ordering: {conf[0]}")

        logging.info(f"Vacuuming: {conf[0]}")
        tbl.vacuum(retention_hours=0, enforce_retention_duration=False, dry_run=False)
        logging.info(f"Done")

if __name__ == "__main__":
    work = sys.argv[1]
    main(work)
