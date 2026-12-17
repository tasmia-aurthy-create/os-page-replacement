Dec 15: Built FIFO, LRU and Clock. No major issues.
Dec 15: Added a thrashing detector using fault rate plus working-set size, since fault rate alone can't tell thrashing apart from a normal cold start.
Dec 15: Built a stdlib http.server backend with a JSON endpoint, so the project needs no extra packages.
Dec 16: Input validation bugs
S: Clearing the Frames box silently ran with 3 frames, and typing abc showed a raw Python error.
T: I had built the server to read the pages and frames from the URL and convert them with int().
A: I made the server reject a blank Frames value and replaced the Python error with readable messages.
R: Both now show a clear error message, and there are unit tests for both.