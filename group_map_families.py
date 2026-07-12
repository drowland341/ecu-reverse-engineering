import csv
import hashlib
from itertools import combinations
from pathlib import Path

from compare_maps import compare_value_lists, read_map


def map_hash(values):
    """
    Create a stable hash from a list of 16-bit map values.

    Identical maps will produce the same hash.
    """
    raw_bytes = bytearray()

    for value in values:
        raw_bytes.extend(value.to_bytes(2, byteorder="big", signed=False))

    return hashlib.sha256(raw_bytes).hexdigest()


def group_identical_maps(data, maps):
    """
    Group maps that have identical dimensions and identical cell values.
    """
    groups_by_key = {}

    for map_name, map_info in maps.items():
        try:
            values = read_map(data, map_info)
        except ValueError as error:
            print(f"Skipping {map_name}: {error}")
            continue

        dimensions = (
            map_info["rows"],
            map_info["columns"],
        )

        key = (
            dimensions,
            map_hash(values),
        )

        if key not in groups_by_key:
            groups_by_key[key] = {
                "rows": map_info["rows"],
                "columns": map_info["columns"],
                "values": values,
                "members": [],
            }

        groups_by_key[key]["members"].append({
            "name": map_name,
            "address": map_info["address"],
        })

    families = []

    for index, family in enumerate(groups_by_key.values(), start=1):
        family_name = f"family_{index:02d}"

        families.append({
            "family_name": family_name,
            "rows": family["rows"],
            "columns": family["columns"],
            "values": family["values"],
            "members": family["members"],
        })

    families.sort(
        key=lambda family: (
            family["columns"],
            family["rows"],
            family["members"][0]["address"],
        )
    )

    # Renumber after sorting
    for index, family in enumerate(families, start=1):
        family["family_name"] = f"family_{index:02d}"

    return families


def compare_families(families):
    """
    Compare unique family representatives that have the same dimensions.
    """
    results = []

    for family_a, family_b in combinations(families, 2):
        dimensions_a = (
            family_a["rows"],
            family_a["columns"],
        )

        dimensions_b = (
            family_b["rows"],
            family_b["columns"],
        )

        if dimensions_a != dimensions_b:
            continue

        metrics = compare_value_lists(
            family_a["values"],
            family_b["values"],
        )

        results.append({
            "family_a": family_a["family_name"],
            "family_b": family_b["family_name"],
            "rows": family_a["rows"],
            "columns": family_a["columns"],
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


def save_family_membership_csv(families, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "family",
            "dimensions",
            "member_count",
            "map_name",
            "address",
        ])

        for family in families:
            for member in family["members"]:
                writer.writerow([
                    family["family_name"],
                    f"{family['columns']}x{family['rows']}",
                    len(family["members"]),
                    member["name"],
                    f"0x{member['address']:05X}",
                ])


def save_family_comparisons_csv(results, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "family_a",
            "family_b",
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
                result["family_a"],
                result["family_b"],
                f"{result['columns']}x{result['rows']}",
                result["exact_match"],
                result["equal_cells"],
                result["total_cells"],
                f"{result['equal_percentage']:.3f}",
                f"{result['mean_absolute_difference']:.3f}",
                result["maximum_absolute_difference"],
                f"{result['normalized_similarity']:.3f}",
            ])


def save_difference_map(
    family_a,
    family_b,
    output_path,
):
    """
    Save B - A as a grid-shaped CSV.

    Positive value:
        family B is larger than family A

    Negative value:
        family B is smaller than family A
    """
    if (
        family_a["rows"] != family_b["rows"]
        or family_a["columns"] != family_b["columns"]
    ):
        raise ValueError("Families must have matching dimensions.")

    differences = [
        value_b - value_a
        for value_a, value_b in zip(
            family_a["values"],
            family_b["values"],
        )
    ]

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="") as file:
        writer = csv.writer(file)

        columns = family_a["columns"]

        for row in range(family_a["rows"]):
            start = row * columns
            end = start + columns
            writer.writerow(differences[start:end])


def print_families(families):
    print(f"\nFound {len(families)} unique map families:\n")

    for family in families:
        members = ", ".join(
            f"{member['name']}@0x{member['address']:05X}"
            for member in family["members"]
        )

        print(
            f"{family['family_name']} | "
            f"{family['columns']}x{family['rows']} | "
            f"{len(family['members'])} member(s)"
        )

        print(f"  {members}")


def print_family_comparisons(results, limit=30):
    if not results:
        print("\nNo same-sized unique families were available.")
        return

    print("\nClosest unique family comparisons:\n")

    for result in results[:limit]:
        print(
            f"{result['family_a']} vs {result['family_b']} | "
            f"{result['columns']}x{result['rows']} | "
            f"equal={result['equal_percentage']:6.2f}% | "
            f"MAE={result['mean_absolute_difference']:8.3f} | "
            f"max={result['maximum_absolute_difference']:5d} | "
            f"similarity={result['normalized_similarity']:6.2f}%"
        )