"""Median frame time per recording, from raw NVIDIA App logs. Run: python frame_time.py

File names are <recording order>_<build>.csv. Both builds: same save, same spot, stock game content.
The first 10 s are warm-up. The log repeats an FPS value until it updates, so repeats are dropped.
"""
import csv
from pathlib import Path
from statistics import median

START, END = 10, 70  # seconds


def frame_times(path):
    times, last = [], None
    with open(path, newline="") as f:
        for row in csv.reader(f):
            try:
                t, fps = float(row[0]), float(row[2])
            except (ValueError, IndexError):  # header, or a line the logger cut short
                continue
            if START <= t <= END and fps != last:
                times.append(1000 / fps)
            last = fps
    return times


runs = {"before": [], "after": []}
for path in sorted(Path(__file__).parent.glob("*.csv")):
    times = frame_times(path)
    runs[path.stem.split("_")[1]].append(median(times))
    print(f"{path.name:14} {median(times):.3f} ms  ({len(times)} samples)")

before, after = median(runs["before"]), median(runs["after"])
spread = max(runs["before"]) - min(runs["before"])
print(f"\nbefore {before:.3f} ms, after {after:.3f} ms, difference {before - after:.3f} ms")
print(f"spread between 'before' runs {spread:.3f} ms -> "
      f"{'passes' if before - after > spread else 'does NOT pass'} the gate (difference > spread)")

# The numbers quoted in cases/05-constant-buffer.md
assert (round(before, 3), round(after, 3), round(spread, 3)) == (8.452, 8.368, 0.116)
