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


if __name__ == "__main__":
    refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
    faults, log = fifo(refs, 3)
    for step in log:
        print(step)
    print("Total faults:", faults)
    assert faults == 10, "FIFO should give 10 faults on this example"
    print("Test passed!")