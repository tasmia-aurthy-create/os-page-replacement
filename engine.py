def fifo(requests, frames):
    """First-In-First-Out page replacement.
    Returns (number_of_faults, step_by_step_log)."""
    memory = []   # pages currently in RAM, oldest first
    log = []
    faults = 0

    for page in requests:
        if page in memory:
            # Hit: page already in RAM, nothing to do
            log.append({"page": page, "fault": False,
                        "evicted": None, "memory": list(memory)})
        else:
            # Fault: page is not in RAM
            faults += 1
            evicted = None
            if len(memory) == frames:
                evicted = memory.pop(0)   # remove the oldest page
            memory.append(page)
            log.append({"page": page, "fault": True,
                        "evicted": evicted, "memory": list(memory)})

    return faults, log

def lru(requests, frames):
    """Least Recently Used: evict the page unused for the longest time."""
    memory = []   # least recently used first, most recently used last
    log = []
    faults = 0

    for page in requests:
        if page in memory:
            memory.remove(page)
            memory.append(page)   # move to "most recent" end
            log.append({"page": page, "fault": False,
                        "evicted": None, "memory": list(memory)})
        else:
            faults += 1
            evicted = None
            if len(memory) == frames:
                evicted = memory.pop(0)   # least recently used
            memory.append(page)
            log.append({"page": page, "fault": True,
                        "evicted": evicted, "memory": list(memory)})

    return faults, log


def clock(requests, frames):
    """Clock (second chance): circular buffer with a use bit per page."""
    slots = [None] * frames
    use = [0] * frames
    hand = 0
    log = []
    faults = 0

    for page in requests:
        if page in slots:
            use[slots.index(page)] = 1   # hit: give it a second chance
            log.append({"page": page, "fault": False, "evicted": None,
                        "memory": list(slots), "use": list(use), "hand": hand})
        else:
            faults += 1
            evicted = None
            while True:
                if slots[hand] is None or use[hand] == 0:
                    evicted = slots[hand]
                    slots[hand] = page
                    use[hand] = 1
                    hand = (hand + 1) % frames
                    break
                use[hand] = 0            # clear the use bit, move on
                hand = (hand + 1) % frames
            log.append({"page": page, "fault": True, "evicted": evicted,
                        "memory": list(slots), "use": list(use), "hand": hand})

    return faults, log


def optimal(requests, frames):
    """Belady's optimal: evict the page whose next use is farthest away.
    Needs to know the future, so it's a benchmark no real OS can run."""
    memory = []
    log = []
    faults = 0

    for i, page in enumerate(requests):
        if page in memory:
            log.append({"page": page, "fault": False,
                        "evicted": None, "memory": list(memory)})
        else:
            faults += 1
            evicted = None
            if len(memory) == frames:
                future = requests[i + 1:]
                evicted = max(memory, key=lambda p: future.index(p)
                              if p in future else len(future))
                memory.remove(evicted)
            memory.append(page)
            log.append({"page": page, "fault": True,
                        "evicted": evicted, "memory": list(memory)})

    return faults, log


if __name__ == "__main__":
    refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
    for name, algo in [("FIFO", fifo), ("LRU", lru), ("Clock", clock)]:
        faults, log = algo(refs, 3)
        print(name, "faults:", faults)

    assert fifo(refs, 3)[0] == 10
    assert lru(refs, 3)[0] == 9
    assert clock(refs, 3)[0] == 9
    print("All tests passed!")
