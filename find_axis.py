import csv
from pathlib import Path

from rom_utils import search_sequence


def find_known_axes(data, axes, output_path=None):
    results = []

    for axis_name, axis_info in axes.items():
        values = axis_info["values"]
        hits = search_sequence(data, values)

        if hits:
            for address in hits:
                results.append({
                    "axis_name": axis_name,
                    "address": address,
                    "length": len(values),
                    "description": axis_info.get("description", ""),
                    "values": values,
                })
        else:
            results.append({
                "axis_name": axis_name,
                "address": None,
                "length": len(values),
                "description": axis_info.get("description", ""),
                "values": values,
            })

    if output_path is not None:
        save_axis_results(results, output_path)

    return results


def save_axis_results(results, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "axis_name",
            "address_hex",
            "length",
            "description",
            "values",
        ])

        for result in results:
            address = result["address"]

            writer.writerow([
                result["axis_name"],
                f"0x{address:05X}" if address is not None else "NOT_FOUND",
                result["length"],
                result["description"],
                " ".join(str(value) for value in result["values"]),
            ])