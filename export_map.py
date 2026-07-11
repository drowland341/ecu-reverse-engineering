import csv
from pathlib import Path

from rom_utils import u16be


def export_map_csv(data, map_info, output_path):
    map_address = map_info["address"]
    rows = map_info["rows"]
    columns = map_info["columns"]

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)

        for row in range(rows):
            row_values = []

            for column in range(columns):
                address = map_address + ((row * columns + column) * 2)
                row_values.append(u16be(data, address))

            writer.writerow(row_values)