from pathlib import Path

ROM_PATH = Path("2007KawasakiSTX15FstockCopy.bin")


def load_rom():
    data = ROM_PATH.read_bytes()
    print(f"Loaded: {ROM_PATH}")
    print(f"Size: {len(data)} bytes")
    return data


def u16be(data, addr):
    return (data[addr] << 8) | data[addr + 1]


def read_words(data, addr, count):
    return [u16be(data, addr + i * 2) for i in range(count)]


def u16be_bytes(values):
    out = bytearray()
    for value in values:
        out.append((value >> 8) & 0xFF)
        out.append(value & 0xFF)
    return bytes(out)


def search_sequence(data, values):
    sequence = u16be_bytes(values)
    hits = []
    start = 0

    while True:
        index = data.find(sequence, start)
        if index == -1:
            break
        hits.append(index)
        start = index + 1

    return hits