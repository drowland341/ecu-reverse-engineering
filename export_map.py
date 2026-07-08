import csv
from rom_utils import u16be


def export_map_csv(data, map_addr, rows, cols, filename):
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)

        for row in range(rows):
            values = []
            for col in range(cols):
                addr = map_addr + ((row * cols + col) * 2)
                values.append(u16be(data, addr))

            writer.writerow(values)

    print(f"Saved: {filename}")