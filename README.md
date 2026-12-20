# Page Replacement & Thrashing Visualizer

When RAM is full, which page should an operating system throw out? And how can you tell when it's spending more time swapping pages than doing useful work?

This project answers both visually, in two hands-on modules. **Who gets kicked out?** animates pages moving between the CPU, RAM and disk under FIFO, LRU, Clock (Second-Chance) or Optimal. **Too many programs** lets you add processes until the system thrashes, then rescue it by suspending some.

## Demo video


https://github.com/user-attachments/assets/95409796-0e43-4040-827d-8940b0ee399b


(4+ min walkthrough with voiceover. The last minute shows the unofficial `GirlyPop` branch.)

## Features

- Animated hits, page faults and evictions, with a plain-English reason for every eviction
- Per-algorithm cues: age for FIFO, recency for LRU, a sweeping hand with reference bits for Clock, next use for Optimal
- Step, Back and Auto-Play controls, with fault counts for all four algorithms on the same requests
- Thrashing simulator with a process slider, 8 or 16 frames, and a "Suspend 2 processes" rescue
- Thrashing detection from re-fault rate + working-set size
- Presets, including Belady's anomaly (where giving FIFO *more* memory causes *more* faults)
- Zero dependencies: Python standard library + plain HTML, CSS and JavaScript
> Just for fun: the `GirlyPop` branch has a pink UI theme (`git checkout GirlyPop`). The official submission is `main`.

## Run it

You need Python 3 and a browser. Nothing to install.

```bash
git clone https://github.com/tasmia-aurthy-create/os-page-replacement.git
cd os-page-replacement
python server.py
```

On Mac or Linux, use `python3 server.py`.

Then open http://localhost:8000

## Run the tests

```bash
python -m unittest -v
```

## How thrashing is detected

The detector runs in the replacement sandbox and gives the "thrashing detected in X of Y windows" summary at the end of a run. The thrashing simulator's alarm works differently: it goes by CPU utilization (green at 65% or more, amber from 38% to 64%, red below 38%).

## How the thrashing simulator works

RAM is split evenly between the active processes. Each process needs 3 pages (two used constantly), so none gets more than 3 frames, and a process squeezed down to 1 frame faults constantly. Each process runs the project's LRU inside its share, and the fault rate is measured. CPU utilization is then estimated with a simple cost model (1 tick per memory access, 6 extra ticks per page fault). It doesn't measure your computer's real CPU or disk.

## Project structure

| File | What it does |
|---|---|
| `engine.py` | FIFO, LRU, Clock and Optimal |
| `multiprog.py` | Multi-process thrashing simulator |
| `thrashing.py` | Working-set thrashing detector |
| `server.py` | Local web server and JSON API, using `http.server` |
| `index.html` | Dashboard UI |
| `experiments.py` | Terminal experiments, including Belady's anomaly |
| `test_edge_cases.py` | Unit and regression tests |
