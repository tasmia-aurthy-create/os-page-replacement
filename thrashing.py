def detect_thrashing(requests, log, frames, window=10, threshold=0.5):
    """Slide a window over the run. For each step (once a full window exists),
    compute the fault rate and the working-set size. Flag thrashing when
    faults are frequent AND the program needs more distinct pages than
    there are frames."""
    results = []
    for i in range(window - 1, len(log)):
        start = i - window + 1
        recent = log[start:i + 1]
        fault_rate = sum(1 for step in recent if step["fault"]) / window
        working_set = len(set(requests[start:i + 1]))
        results.append({
            "step": i,
            "fault_rate": fault_rate,
            "working_set": working_set,
            "thrashing": fault_rate > threshold and working_set > frames,
        })
    return results


def thrashing_summary(results):
    """How many windows were flagged, and the percentage."""
    if not results:
        return 0, 0.0
    flagged = sum(1 for r in results if r["thrashing"])
    return flagged, 100 * flagged / len(results)