Dec 15: Built FIFO, LRU and Clock. No major issues.
Dec 15: Added a thrashing detector using fault rate plus working-set size, since fault rate alone can't tell thrashing apart from a normal cold start.
Dec 15: Built a stdlib http.server backend with a JSON endpoint, so the project needs no extra packages.
Dec 16: Thrashing detector bug
S: It called a program with 70/70 faults "Healthy", and a program that never reused a page "Thrashing".
T: I had built the detector using fault rate + working-set size over a fixed 10-request window.
A: Clearing the Frames box silently ran with 3 frames instead of showing an error
R: Typing abc showed a raw Python error: invalid literal for int() with base 10: 'abc'
