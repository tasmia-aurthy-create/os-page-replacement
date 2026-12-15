Dec 15: Built FIFO, LRU and Clock. No major issues.
Dec 15: Added a thrashing detector using fault rate plus working-set size, since fault rate alone can't tell thrashing apart from a normal cold start.
Dec 15: Built a stdlib http.server backend with a JSON endpoint, so the project needs no extra packages.