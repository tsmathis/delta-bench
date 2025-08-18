def format_table_label_compact(table_name):
    parts = table_name.split("-")
    if "chemsys" in table_name:
        zorder_sym = "CS"
        color = "#8B0000"
    elif "fp" in table_name:
        zorder_sym = "FP"
        color = "#006400"
    else:
        zorder_sym = "B"
        color = "#00008B"

    rg_size = ""
    if "-rg" in table_name:
        for i, part in enumerate(parts):
            if part == "rg" and i > 0:
                try:
                    num = int(parts[i - 1])
                    if num >= 1024:
                        rg_size = f"{num//1024}k"
                    else:
                        rg_size = str(num)
                except ValueError:
                    pass
    else:
        rg_size = "∞"

    fs = "1G" if "512" not in parts else "512M"
    return f"{zorder_sym}\n{rg_size}\n{fs}", color


def get_rg_size(table_name):
    if "-rg" not in table_name:
        return 0

    parts = table_name.split("-")
    for i, part in enumerate(parts):
        if part == "rg" and i > 0:
            try:
                return int(parts[i - 1])
            except ValueError:
                pass
    return float("inf")
