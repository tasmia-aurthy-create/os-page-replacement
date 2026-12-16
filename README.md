# Page Replacement & Thrashing Visualizer

When RAM is full, which page should an operating system throw out? And how can you tell when it's spending more time swapping pages than doing useful work?

This project answers both visually. It runs **FIFO, LRU and Clock (Second-Chance)** side by side on the same sequence of page requests, animates every hit and fault, and flags **thrashing** using a working-set detector.

![Dashboard showing FIFO, LRU and Clock compared, with animated frames and a fault rate chart](screenshot.png)

## Features

- Side-by-side comparison of three page replacement algorithms
- Step, Back and Play controls to watch memory frames change one request at a time
- Live fault-rate chart
- Thrashing detection from re-fault rate + working-set size
- Presets, including Belady's anomaly (where giving FIFO *more* memory causes *more* faults)
- Zero dependencies: Python standard library + plain HTML, CSS and JavaScript

## Run it

You need Python 3 and a browser. Nothing to install.

```bash
git clone https://github.com/tasmia-aurthy-create/os-page-replacement.git
cd os-page-replacement
python server.py
```

Then open http://localhost:8000

## Run the tests

```bash
python -m unittest -v
```

## How thrashing is detected

A sliding window (at least 10 requests, and at least twice the number of frames) is flagged when both are true:

1. More than half of its requests are faults on pages that were **already used before**. First-time faults are ignored, since no amount of RAM prevents them.
2. Its **working set** (the number of distinct pages in the window) is larger than the number of frames.

This is a heuristic for teaching and visualization. It doesn't measure real CPU utilization or disk I/O.

## Project structure

| File | What it does |
|---|---|
| `engine.py` | FIFO, LRU and Clock |
| `thrashing.py` | Working-set thrashing detector |
| `server.py` | Local web server and JSON API, using `http.server` |
| `index.html` | Dashboard UI |
| `experiments.py` | Terminal experiments, including Belady's anomaly |
| `test_edge_cases.py` | Unit and regression tests |