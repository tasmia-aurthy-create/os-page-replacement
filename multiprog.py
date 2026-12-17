"""Thrashing model for Module 2: N processes sharing a fixed number of frames.

RAM is sliced as evenly as possible between the processes. Each process needs
3 pages (two constantly, one now and then) and runs our real LRU from engine.py
inside its own slice, so the fault rate is measured, not made up.

CPU utilization then comes from a deliberately simple cost model: one memory
access takes 1 tick and each page fault adds DISK_TICKS of waiting for the disk.
"""
import random

from engine import lru

PAGE_WEIGHTS = [0.62, 0.35, 0.03]   # hot, hot, occasional
DISK_TICKS = 6
SAMPLES = 4000


def split_frames(processes, frames):
    """Slice RAM evenly; the first few processes get any leftover frames."""
    share, extra = divmod(frames, processes)
    return [min(3, share + (1 if i < extra else 0)) for i in range(processes)]


def simulate(processes, frames, seed=7, rounds=60):
    slices = split_frames(processes, frames)
    logs, faults = [], 0
    for pid, size in enumerate(slices):
        rng = random.Random(seed + pid)
        refs = [0, 1, 2] + rng.choices(range(3), PAGE_WEIGHTS, k=SAMPLES)
        _, log = lru(refs, size)
        faults += sum(step["fault"] for step in log[3:])   # skip the cold start
        logs.append(log[3:])

    rate = faults / (processes * SAMPLES)
    cpu = 100 / (1 + rate * DISK_TICKS)

    # A short round-robin recording for the page to animate.
    trace = []
    for i in range(rounds):
        for pid in range(processes):
            step = logs[pid][i]
            trace.append({"pid": pid, "page": step["page"],
                          "fault": step["fault"], "evicted": step["evicted"],
                          "memory": step["memory"]})

    return {"processes": processes, "frames": frames, "slices": slices,
            "fault_rate": round(100 * rate, 1), "cpu": round(cpu),
            "disk": round(100 - cpu), "trace": trace}


if __name__ == "__main__":
    for frames in (8, 16):
        for n in range(1, 9):
            r = simulate(n, frames)
            print(frames, "frames", n, "procs", r["slices"], "cpu", r["cpu"], "faults", r["fault_rate"])
