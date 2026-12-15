# Stutter view of [FRAME] logs: each line is one second (avg frame ms + worst frame "max").
# Gameplay seconds only: avg < 40 ms, 15..250 frames and gpu3d >= 20% (menu/loading/quit seconds idle the GPU).
# A second with several hitches counts once, so "per min" is seconds with a hitch, not single hitches.
# Usage: python hitch_stats.py LOG...   (logs written by frame_timeline.diff)
import re, sys, statistics as st

PAT = re.compile(r'^\[FRAME\] (\d+)f ([\d.]+)ms max ([\d.]+) .*?\| game ([\d.]+) gc ([\d.]+) \| gpu3d (\S+)')

for path in sys.argv[1:]:
    rows = []
    for line in open(path, encoding='utf-8', errors='replace'):
        m = PAT.match(line)
        if m:
            f, avg, mx = int(m.group(1)), float(m.group(2)), float(m.group(3))
            gpu = m.group(6).rstrip('%')
            if 15 <= f <= 250 and avg < 40 and gpu.isdigit() and int(gpu) >= 20:
                rows.append((f, avg, mx, float(m.group(4)), float(m.group(5))))
    if not rows:
        print(f'{path}: no gameplay seconds'); continue
    n = len(rows)
    mx = [r[2] for r in rows]
    per_min = lambda k: k * 60.0 / n
    c33, c50, c100 = (sum(x > t for x in mx) for t in (33.3, 50, 100))
    print(f'== {path.split(chr(92))[-1].split("/")[-1]}')
    print(f'   gameplay seconds {n}, avg fps {st.mean(r[0] for r in rows):.0f}, '
          f'avg frame {st.mean(r[1] for r in rows):.2f} ms, game {st.mean(r[3] for r in rows):.2f} ms, gc {st.mean(r[4] for r in rows):.2f} ms')
    print(f'   worst frame per second: median {st.median(mx):.1f} ms, p90 {sorted(mx)[int(n*0.9)-1]:.1f} ms, max {max(mx):.0f} ms')
    print(f'   seconds with a hitch  >33ms {c33} ({per_min(c33):.1f}/min)  >50ms {c50} ({per_min(c50):.1f}/min)  >100ms {c100} ({per_min(c100):.1f}/min)')
