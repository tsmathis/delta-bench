import sys

from deltalake import DeltaTable, WriterProperties


# https://github.com/bloomberg/memray/issues/731 -> perlmutter filesystem + memray output headers

def main(table):
    spill_size = 500 * 1024 * 1024 * 1024
    gb = 1024 * 1024 * 1024

    tbl = DeltaTable(f"/pscratch/sd/t/tsm/memray-tests/{table}")
    tbl.optimize.z_order(
        ["batch_id", "chemsys", "formula_pretty"],
        writer_properties=WriterProperties(compression="SNAPPY", max_row_group_size=1024),
        target_size=gb,
        max_spill_size=spill_size,
    )


if __name__ == "__main__":
    main(table=sys.argv[1])
