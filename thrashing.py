def detect_thrashing(requests, log, frames, window=10, threshold=0.5):
    """Flag a window as thrashing when the program keeps faulting on pages
    it has already used AND needs more distinct pages than there are frames.
    First-time (compulsory) faults don't count: more RAM can't prevent them."""
    window = max(window, 2 * frames)   # window must be able to exceed frames
    results = []
    for i in range(window - 1, len(log)):
        start = i - window + 1
        refaults = sum(1 for j in range(start, i + 1)
                       if log[j]["fault"] and requests[j] in requests[:j])
        fault_rate = refaults / window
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