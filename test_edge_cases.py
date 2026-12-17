"""Edge-case tests. Run with:  python -m unittest -v"""
import unittest

from engine import fifo, lru, clock, optimal
from multiprog import simulate
from server import parse_refs, parse_frames
from thrashing import detect_thrashing, thrashing_summary

ALGOS = [fifo, lru, clock, optimal]


def flagged(refs, frames, algo=lru):
    _, log = algo(refs, frames)
    return thrashing_summary(detect_thrashing(refs, log, frames))[0]


class TestAlgorithms(unittest.TestCase):
    def test_no_requests(self):
        for algo in ALGOS:
            self.assertEqual(algo([], 3), (0, []))

    def test_one_frame(self):
        for algo in ALGOS:
            self.assertEqual(algo([1, 2, 1, 2], 1)[0], 4)

    def test_same_page_repeated(self):
        for algo in ALGOS:
            self.assertEqual(algo([5] * 50, 3)[0], 1)

    def test_everything_fits(self):
        for algo in ALGOS:
            self.assertEqual(algo([1, 2, 3] * 10, 3)[0], 3)

    def test_beladys_anomaly(self):
        refs = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        self.assertEqual(fifo(refs, 3)[0], 9)
        self.assertEqual(fifo(refs, 4)[0], 10)


class TestThrashingDetector(unittest.TestCase):
    def test_loop_larger_than_memory(self):
        # Regression: a fixed 10-request window used to miss this
        self.assertGreater(flagged(list(range(14)) * 5, 10), 0)

    def test_scan_with_no_reuse(self):
        # Regression: first-time faults used to be counted as thrashing
        self.assertEqual(flagged(list(range(30)), 3), 0)

    def test_working_set_fits(self):
        self.assertEqual(flagged([1, 2, 3] * 20, 3), 0)

    def test_too_short_for_a_window(self):
        refs = [1, 2, 3]
        _, log = lru(refs, 3)
        self.assertEqual(detect_thrashing(refs, log, 3), [])


class TestOptimal(unittest.TestCase):
    def test_textbook_sequence(self):
        refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
        self.assertEqual(optimal(refs, 3)[0], 9)

    def test_never_worse_than_the_others(self):
        refs = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        for frames in range(2, 6):
            best = optimal(refs, frames)[0]
            for algo in [fifo, lru, clock]:
                self.assertLessEqual(best, algo(refs, frames)[0])


class TestMultiprogramming(unittest.TestCase):
    def test_few_processes_keep_cpu_busy(self):
        self.assertGreater(simulate(3, 8)["cpu"], 80)

    def test_six_processes_thrash(self):
        self.assertLess(simulate(6, 8)["cpu"], 38)

    def test_suspending_two_recovers(self):
        self.assertGreater(simulate(4, 8)["cpu"], 65)

    def test_more_ram_helps(self):
        self.assertGreater(simulate(6, 16)["cpu"], simulate(6, 8)["cpu"])


class TestInput(unittest.TestCase):
    def test_commas_and_spaces(self):
        self.assertEqual(parse_refs("1, 2  3,4"), [1, 2, 3, 4])

    def test_bad_pages(self):
        for text in ["", "   ", "-1 2", "1 " * 201]:
            with self.assertRaises(ValueError):
                parse_refs(text)

    def test_letters_give_a_readable_error(self):
        with self.assertRaisesRegex(ValueError, "whole numbers"):
            parse_refs("1 2 abc")

    def test_bad_frames(self):
        for text in ["", "0", "21", "2.5", "abc"]:
            with self.assertRaisesRegex(ValueError, "between 1 and 20"):
                parse_frames(text)


if __name__ == "__main__":
    unittest.main()