from __future__ import annotations

import csv
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


# ---------------------------------------------------------------------------
# Project configuration
# ---------------------------------------------------------------------------

# find_code_regions.py is inside:
# ecu-reverse-engineering/roms/find_code_regions.py
#
# Therefore parent.parent is:
# ecu-reverse-engineering/
PROJECT_ROOT = Path(__file__).resolve().parent.parent

ROM_PATH = PROJECT_ROOT / "2007KawasakiSTX15FstockCopy.bin"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

CSV_OUTPUT_PATH = OUTPUT_DIR / "code_region_scores.csv"
SUMMARY_OUTPUT_PATH = OUTPUT_DIR / "likely_code_regions.txt"

WINDOW_SIZE = 512
STEP_SIZE = 128
TOP_RESULTS = 40
MERGE_THRESHOLD = 45.0

# Known calibration/map area identified in WinOLS.
# The end address is exclusive.
EXCLUDED_RANGES = [
    (0x0400A, 0x07C00),
]


@dataclass
class RegionScore:
    start: int
    end: int
    score: float
    entropy: float
    unique_bytes: int
    ff_ratio: float
    zero_ratio: float
    dominant_ratio: float
    word_unique_ratio: float
    transition_ratio: float
    longest_run: int


def shannon_entropy(data: bytes) -> float:
    """Calculate Shannon entropy in bits per byte."""
    if not data:
        return 0.0

    counts = Counter(data)
    length = len(data)

    return -sum(
        (count / length) * math.log2(count / length)
        for count in counts.values()
    )


def longest_identical_run(data: bytes) -> int:
    """Return the longest run of one repeated byte."""
    if not data:
        return 0

    longest = 1
    current = 1

    for index in range(1, len(data)):
        if data[index] == data[index - 1]:
            current += 1
            longest = max(longest, current)
        else:
            current = 1

    return longest


def transition_ratio(data: bytes) -> float:
    """
    Return the fraction of adjacent byte pairs that differ.

    Executable code usually changes frequently. Blank or padded regions
    normally have a low transition ratio.
    """
    if len(data) < 2:
        return 0.0

    transitions = sum(
        1
        for index in range(1, len(data))
        if data[index] != data[index - 1]
    )

    return transitions / (len(data) - 1)


def read_big_endian_words(data: bytes) -> list[int]:
    """Interpret data as aligned big-endian 16-bit values."""
    usable_length = len(data) - (len(data) % 2)

    return [
        int.from_bytes(data[index:index + 2], byteorder="big")
        for index in range(0, usable_length, 2)
    ]


def overlaps_excluded_range(start: int, end: int) -> bool:
    """Return True when a window overlaps a known excluded data range."""
    return any(
        start < excluded_end and end > excluded_start
        for excluded_start, excluded_end in EXCLUDED_RANGES
    )


def calculate_region_score(
    start: int,
    end: int,
    data: bytes,
) -> RegionScore:
    """
    Calculate a heuristic score for how code-like a region appears.

    This does not prove that a region is executable. It ranks areas that
    are less likely to be blank space, padding, or smooth calibration data.
    """
    length = len(data)
    counts = Counter(data)

    entropy = shannon_entropy(data)
    unique_bytes = len(counts)

    ff_ratio = counts.get(0xFF, 0) / length
    zero_ratio = counts.get(0x00, 0) / length
    dominant_ratio = max(counts.values()) / length

    words = read_big_endian_words(data)
    word_unique_ratio = (
        len(set(words)) / len(words)
        if words
        else 0.0
    )

    transitions = transition_ratio(data)
    longest_run = longest_identical_run(data)

    score = 0.0

    # Code commonly has moderate-to-high entropy.
    if 5.0 <= entropy <= 7.5:
        score += 30.0
    elif 4.0 <= entropy < 5.0:
        score += 18.0
    elif 3.0 <= entropy < 4.0:
        score += 8.0
    elif entropy > 7.5:
        score += 15.0
    else:
        score -= 20.0

    # Reward byte and word diversity.
    score += min(unique_bytes / 256.0, 1.0) * 20.0
    score += word_unique_ratio * 20.0

    # Reward frequent byte changes.
    score += transitions * 15.0

    # Penalize blank and heavily repeated areas.
    score -= ff_ratio * 80.0
    score -= zero_ratio * 50.0
    score -= dominant_ratio * 25.0

    if longest_run >= 64:
        score -= 40.0
    elif longest_run >= 32:
        score -= 25.0
    elif longest_run >= 16:
        score -= 12.0
    elif longest_run >= 8:
        score -= 5.0

    return RegionScore(
        start=start,
        end=end,
        score=score,
        entropy=entropy,
        unique_bytes=unique_bytes,
        ff_ratio=ff_ratio,
        zero_ratio=zero_ratio,
        dominant_ratio=dominant_ratio,
        word_unique_ratio=word_unique_ratio,
        transition_ratio=transitions,
        longest_run=longest_run,
    )


def scan_binary(binary: bytes) -> list[RegionScore]:
    """Scan the ROM using overlapping fixed-size windows."""
    results: list[RegionScore] = []

    final_start = len(binary) - WINDOW_SIZE

    for start in range(0, final_start + 1, STEP_SIZE):
        end = start + WINDOW_SIZE

        if overlaps_excluded_range(start, end):
            continue

        results.append(
            calculate_region_score(
                start=start,
                end=end,
                data=binary[start:end],
            )
        )

    return results


def merge_high_scoring_windows(
    results: list[RegionScore],
) -> list[tuple[int, int, float, float, int]]:
    """
    Merge overlapping high-scoring windows.

    Returns:
        start
        end
        average score
        highest score
        contributing window count
    """
    selected = sorted(
        (
            result
            for result in results
            if result.score >= MERGE_THRESHOLD
        ),
        key=lambda result: result.start,
    )

    if not selected:
        return []

    merged: list[tuple[int, int, float, float, int]] = []

    current_start = selected[0].start
    current_end = selected[0].end
    total_score = selected[0].score
    highest_score = selected[0].score
    window_count = 1

    for result in selected[1:]:
        if result.start <= current_end + STEP_SIZE:
            current_end = max(current_end, result.end)
            total_score += result.score
            highest_score = max(highest_score, result.score)
            window_count += 1
        else:
            merged.append(
                (
                    current_start,
                    current_end,
                    total_score / window_count,
                    highest_score,
                    window_count,
                )
            )

            current_start = result.start
            current_end = result.end
            total_score = result.score
            highest_score = result.score
            window_count = 1

    merged.append(
        (
            current_start,
            current_end,
            total_score / window_count,
            highest_score,
            window_count,
        )
    )

    return merged


def write_csv(results: list[RegionScore]) -> None:
    """Write all scanned window scores to CSV."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "start_hex",
        "end_hex",
        "score",
        "entropy",
        "unique_bytes",
        "ff_ratio",
        "zero_ratio",
        "dominant_ratio",
        "word_unique_ratio",
        "transition_ratio",
        "longest_run",
    ]

    with CSV_OUTPUT_PATH.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        for result in sorted(results, key=lambda item: item.start):
            writer.writerow(
                {
                    "start_hex": f"0x{result.start:05X}",
                    "end_hex": f"0x{result.end - 1:05X}",
                    "score": f"{result.score:.3f}",
                    "entropy": f"{result.entropy:.3f}",
                    "unique_bytes": result.unique_bytes,
                    "ff_ratio": f"{result.ff_ratio:.4f}",
                    "zero_ratio": f"{result.zero_ratio:.4f}",
                    "dominant_ratio": f"{result.dominant_ratio:.4f}",
                    "word_unique_ratio": (
                        f"{result.word_unique_ratio:.4f}"
                    ),
                    "transition_ratio": (
                        f"{result.transition_ratio:.4f}"
                    ),
                    "longest_run": result.longest_run,
                }
            )


def build_summary(
    ranked: list[RegionScore],
    merged_regions: list[tuple[int, int, float, float, int]],
) -> str:
    """Create a human-readable console and text-file summary."""
    lines: list[str] = []

    lines.append(f"ROM: {ROM_PATH}")
    lines.append(f"ROM size: 0x{ROM_PATH.stat().st_size:X}")
    lines.append(f"Window size: 0x{WINDOW_SIZE:X}")
    lines.append(f"Step size: 0x{STEP_SIZE:X}")
    lines.append("")

    lines.append("Excluded ranges:")
    for start, end in EXCLUDED_RANGES:
        lines.append(f"  0x{start:05X}-0x{end - 1:05X}")

    lines.append("")
    lines.append("Highest-scoring windows:")
    lines.append(
        f"{'Rank':>4} "
        f"{'Start':>9} "
        f"{'End':>9} "
        f"{'Score':>8} "
        f"{'Entropy':>8} "
        f"{'Unique':>7} "
        f"{'FF%':>7} "
        f"{'00%':>7} "
        f"{'Run':>5}"
    )

    for rank, result in enumerate(
        ranked[:TOP_RESULTS],
        start=1,
    ):
        lines.append(
            f"{rank:>4} "
            f"0x{result.start:05X} "
            f"0x{result.end - 1:05X} "
            f"{result.score:>8.2f} "
            f"{result.entropy:>8.3f} "
            f"{result.unique_bytes:>7} "
            f"{result.ff_ratio * 100:>6.1f}% "
            f"{result.zero_ratio * 100:>6.1f}% "
            f"{result.longest_run:>5}"
        )

    lines.append("")
    lines.append(
        "Merged likely-code regions "
        f"(window score >= {MERGE_THRESHOLD:.1f}):"
    )

    if not merged_regions:
        lines.append("  No regions exceeded the threshold.")
    else:
        for (
            start,
            end,
            average_score,
            highest_score,
            window_count,
        ) in merged_regions:
            lines.append(
                f"  0x{start:05X}-0x{end - 1:05X} "
                f"length=0x{end - start:X} "
                f"average={average_score:.2f} "
                f"peak={highest_score:.2f} "
                f"windows={window_count}"
            )

    return "\n".join(lines)


def main() -> None:
    if not ROM_PATH.is_file():
        raise FileNotFoundError(
            "ROM file was not found.\n"
            f"Expected location:\n{ROM_PATH}"
        )

    binary = ROM_PATH.read_bytes()

    if len(binary) < WINDOW_SIZE:
        raise ValueError(
            f"ROM is only {len(binary)} bytes, which is smaller than "
            f"the configured {WINDOW_SIZE}-byte scan window."
        )

    print(f"Loading ROM: {ROM_PATH.name}")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"ROM size: {len(binary):,} bytes / 0x{len(binary):X}")
    print("Scanning...")

    results = scan_binary(binary)

    if not results:
        raise RuntimeError(
            "No scan windows were produced. Check the excluded ranges."
        )

    ranked = sorted(
        results,
        key=lambda result: result.score,
        reverse=True,
    )

    merged_regions = merge_high_scoring_windows(results)
    merged_regions.sort(
        key=lambda region: region[3],
        reverse=True,
    )

    write_csv(results)

    summary = build_summary(ranked, merged_regions)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_OUTPUT_PATH.write_text(summary, encoding="utf-8")

    print()
    print(summary)
    print()
    print(f"CSV saved to: {CSV_OUTPUT_PATH}")
    print(f"Summary saved to: {SUMMARY_OUTPUT_PATH}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}")
        raise SystemExit(1)