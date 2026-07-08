from rom_utils import search_sequence


def find_known_axes(data):
    axes = {
        "X-axis 0400A": [
            256, 320, 384, 448, 512,
            640, 768, 896, 1024,
            1152, 1280, 1408,
            1536, 1664, 1792,
            1920, 2048
        ],
        "Y-axis 0400A": [
            392, 561, 628, 687, 729,
            771, 813, 856, 898, 919,
            940, 960, 982, 1003, 1024
        ],
    }

    for name, values in axes.items():
        print(f"\nSearching for {name}...")
        hits = search_sequence(data, values)

        if hits:
            for h in hits:
                print(f"{name} found at 0x{h:05X}")
        else:
            print(f"{name}: no exact match")