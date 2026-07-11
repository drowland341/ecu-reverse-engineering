import csv
from itertools import combinations
from pathlib import Path

from rom_utils import u16be


def read_map(data, map_info):
    """
    Read one 16-bit big-endian map from the ROM and return
    its values as a flat list.
    """
    address = map_info["address"]
    rows = map_info["rows"]
    columns = map_info["columns"]
    total_cells = rows * columns

    required_bytes = total_cells * 2
    end_address = address + required_bytes

    if address < 0 or end_address > len(data):
        raise ValueError(
            f"Map at 0x{address:05X} extends beyond the ROM "
            f"(ends at 0x{end_address:05X})."
        )

    return [
        u16be(data, address + index * 2)
        for index in range(total_cells)
    ]


def compare_value_lists(values_a, values_b):
    """
    Compare two same-sized lists of raw map values.

    Returns:
      - exact_match
      - equal cell count
      - equal cell percentage
      - mean absolute difference
      - maximum absolute difference
      - normalized similarity score
    """
    if len(values_a) != len(values_b):
        raise ValueError("Cannot compare maps with different cell counts.")

    if not values_a:
        raise ValueError("Cannot compare empty maps.")

    differences = [
        abs(value_a - value_b)
        for value_a, value_b in zip(values_a, values_b)
    ]

    equal_cells = sum(
        value_a == value_b
        for value_a, value_b in zip(values_a, values_b)
    )

    total_cells = len(values_a)
    equal_percentage = (equal_cells / total_cells) * 100.0
    mean_absolute_difference = sum(differences) / total_cells
    maximum_absolute_difference = max(differences)

    combined_minimum = min(min(values_a), min(values_b))
    combined_maximum = max(max(values_a), max(values_b))
    combined_range = combined_maximum - combined_minimum

    if combined_range == 0:
        normalized_similarity = (
            100.0 if maximum_absolute_difference == 0 else 0.0
        )
    else:
        normalized_error = mean_absolute_difference / combined_range
        normalized_similarity = max(
            0.0,
            100.0 * (1.0 - normalized_error),
        )

    return {
        "exact_match": maximum_absolute_difference == 0,
        "total_cells": total_cells,
        "equal_cells": equal_cells,
        "equal_percentage": equal_percentage,
        "mean_absolute_difference": mean_absolute_difference,
        "maximum_absolute_difference": maximum_absolute_difference,
        "normalized_similarity": normalized_similarity,
    }


def compare_profile_maps(data, maps):
    """
    Compare every pair of profile maps that has matching dimensions.
    """
    results = []
    map_cache = {}

    for map_name, map_info in maps.items():
        try:
            map_cache[map_name] = read_map(data, map_info)
        except ValueError as error:
            print(f"Skipping {map_name}: {error}")

    for (name_a, info_a), (name_b, info_b) in combinations(
        maps.items(), 2
    ):
        dimensions_a = (info_a["rows"], info_a["columns"])
        dimensions_b = (info_b["rows"], info_b["columns"])

        if dimensions_a != dimensions_b:
            continue

        if name_a not in map_cache or name_b not in map_cache:
            continue

        metrics = compare_value_lists(
            map_cache[name_a],
            map_cache[name_b],
        )

        results.append({
            "map_a": name_a,
            "address_a": info_a["address"],
            "map_b": name_b,
            "address_b": info_b["address"],
            "rows": info_a["rows"],
            "columns": info_a["columns"],
            **metrics,
        })

    results.sort(
        key=lambda result: (
            result["normalized_similarity"],
            result["equal_percentage"],
        ),
        reverse=True,
    )

    return results


def save_comparison_csv(results, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "map_a",
            "address_a",
            "map_b",
            "address_b",
            "dimensions",
            "exact_match",
            "equal_cells",
            "total_cells",
            "equal_percentage",
            "mean_absolute_difference",
            "maximum_absolute_difference",
            "normalized_similarity",
        ])

        for result in results:
            writer.writerow([
                result["map_a"],
                f"0x{result['address_a']:05X}",
                result["map_b"],
                f"0x{result['address_b']:05X}",
                f"{result['columns']}x{result['rows']}",
                result["exact_match"],
                result["equal_cells"],
                result["total_cells"],
                f"{result['equal_percentage']:.3f}",
                f"{result['mean_absolute_difference']:.3f}",
                result["maximum_absolute_difference"],
                f"{result['normalized_similarity']:.3f}",
            ])


def print_top_comparisons(results, limit=30):
    if not results:
        print("\nNo same-sized map pairs were available for comparison.")
        return

    print(f"\nTop {min(limit, len(results))} map comparisons:\n")

    for result in results[:limit]:
        exact_label = " EXACT" if result["exact_match"] else ""

        print(
            f"{result['map_a']} (0x{result['address_a']:05X})  vs  "
            f"{result['map_b']} (0x{result['address_b']:05X}) | "
            f"{result['columns']}x{result['rows']} | "
            f"similarity={result['normalized_similarity']:6.2f}% | "
            f"equal={result['equal_percentage']:6.2f}% | "
            f"MAE={result['mean_absolute_difference']:8.2f}"
            f"{exact_label}"
        )