from engine import fifo, lru, clock
from thrashing import detect_thrashing, thrashing_summary

ALGOS = [("FIFO", fifo), ("LRU", lru), ("Clock", clock)]

print("=== Experiment 1: classic sequence, 3/4/5 frames ===")
refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
for frames in (3, 4, 5):
    row = [f"{name}: {algo(refs, frames)[0]}" for name, algo in ALGOS]
    print(f"frames={frames} ->", " | ".join(row))

print("\n=== Experiment 2: Belady's anomaly (FIFO) ===")
belady = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
f3 = fifo(belady, 3)[0]
f4 = fifo(belady, 4)[0]
print(f"FIFO with 3 frames: {f3} faults")
print(f"FIFO with 4 frames: {f4} faults (MORE frames, MORE faults!)")
assert f3 == 9 and f4 == 10

print("\n=== Experiment 3: thrashing vs. healthy program ===")
thrash_refs = [1, 2, 3, 4, 5] * 6   # loops over 5 pages, only 3 frames
healthy_refs = [1, 2, 1, 2, 3, 1, 2, 1, 2, 3] * 3   # reuses a few pages
for label, seq in [("Thrashing sequence", thrash_refs),
                   ("Healthy sequence", healthy_refs)]:
    faults, log = lru(seq, 3)
    results = detect_thrashing(seq, log, 3)
    flagged, pct = thrashing_summary(results)
    print(f"{label}: {faults}/{len(seq)} faults, "
          f"{flagged} windows flagged ({pct:.0f}%)")