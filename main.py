from pathlib import Path

from find_axis import search_sequence
from rom_utils import load_rom

ROM = Path("roms/2007_STX15F.bin")


def main():
    data = load_rom(ROM)

    print(f"Loaded {ROM.name}")
    print(f"ROM size: {len(data)} bytes")

    # Find RPM axis
    rpm_axis = [
        256,320,384,448,512,
        640,768,896,1024,
        1152,1280,1408,
        1536,1664,1792,
        1920,2048
    ]

    hits = search_sequence(data, rpm_axis)

    if hits:
        print("RPM axis found:")
        for h in hits:
            print(hex(h))


if __name__ == "__main__":
    main()