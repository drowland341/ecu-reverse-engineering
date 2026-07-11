from pathlib import Path

from export_map import export_map_csv
from find_axis import find_known_axes
from profiles.stx15f_2007 import PROFILE
from rom_utils import load_rom
from compare_maps import (
    compare_profile_maps,
    print_top_comparisons,
    save_comparison_csv,
)

ROM_PATH = Path("roms/2007KawasakiSTX15FstockCopy.bin")
OUTPUT_DIRECTORY = Path("outputs")


def main():
    data = load_rom(ROM_PATH)

    print(f"\nProfile: {PROFILE['name']}")

    axis_results = find_known_axes(
        data=data,
        axes=PROFILE["axes"],
        output_path=OUTPUT_DIRECTORY / "axis_hits.csv",
    )

    print("\nAxis search results:")

    for result in axis_results:
        if result["address"] is None:
            print(f"  {result['axis_name']}: not found")
        else:
            print(
                f"  {result['axis_name']}: "
                f"0x{result['address']:05X}"
            )

    for map_name, map_info in PROFILE["maps"].items():
        output_path = OUTPUT_DIRECTORY / f"{map_name}.csv"

        export_map_csv(
            data=data,
            map_info=map_info,
            output_path=output_path,
        )

        print(
            f"Exported {map_name} from "
            f"0x{map_info['address']:05X} to {output_path}"
        )
        comparison_results = compare_profile_maps(
            data=data,
            maps=PROFILE["maps"],
        )

        print_top_comparisons(
            comparison_results,
            limit=40,
        )

        save_comparison_csv(
            comparison_results,
            OUTPUT_DIRECTORY / "map_comparisons.csv",
        )

print("\nSaved: outputs/map_comparisons.csv")

if __name__ == "__main__":
    main()