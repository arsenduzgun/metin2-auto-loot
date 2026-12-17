"""Offline tests: simulated keyboard only, no actual input is sent."""
import time
import unittest
from unittest.mock import patch
from engine import Macro, choose_timing


class FakeKeyboard:
    def __init__(self):
        self.events = []
        self.held = False
        self.fail_release = False

    def down(self):
        if self.held:
            raise AssertionError("Duplicate key-down")
        self.held = True
        self.events.append(("down", time.perf_counter()))

    def up(self):
        if self.fail_release:
            raise OSError("Mock release failure")
        self.held = False
        self.events.append(("up", time.perf_counter()))


def wait_for(condition, timeout=2):
    end = time.perf_counter() + timeout
    while not condition():
        if time.perf_counter() >= end:
            raise AssertionError("Timed out")
        time.sleep(0.002)


class MacroTests(unittest.TestCase):
    def setUp(self):
        self.keyboard = FakeKeyboard()
        self.macro = Macro(self.keyboard)

    def tearDown(self):
        self.keyboard.fail_release = False
        self.macro.stop()
        if self.macro.thread:
            self.macro.thread.join(2)
        self.macro.stop()
        self.assertFalse(self.macro.running)
        self.assertFalse(self.keyboard.held)

    def test_ranges(self):
        samples = [choose_timing() for _ in range(1000)]
        self.assertTrue(all(.150 <= i <= .200 and .080 <= h <= .110
                            for i, h in samples))
        self.assertGreater(len(set(samples)), 1)

    def test_start_to_start_interval(self):
        with patch("engine.choose_timing", return_value=(.175, .095)):
            self.macro.start(lambda: True)
            wait_for(lambda: len(self.keyboard.events) >= 6)
            self.macro.stop()
            self.macro.thread.join(2)
        events = self.keyboard.events
        self.assertEqual([e[0] for e in events[:6]], ["down","up"] * 3)
        for n in (0,2,4):
            self.assertGreaterEqual(events[n+1][1] - events[n][1], .090)
        for n in (0,2):
            self.assertGreaterEqual(events[n+2][1] - events[n][1], .170)

    def test_stop_releases(self):
        self.macro.start(lambda: True)
        wait_for(lambda: self.keyboard.held)
        self.macro.stop()
        self.macro.thread.join(1)
        self.assertFalse(self.keyboard.held)

    def test_focus_change_releases(self):
        focused = [True]
        self.macro.start(lambda: focused[0])
        wait_for(lambda: self.keyboard.held)
        focused[0] = False
        self.macro.thread.join(1)
        self.assertFalse(self.keyboard.held)
        self.assertIn("focus", self.macro.status)

    def test_no_overlapping_workers(self):
        self.macro.start(lambda: True)
        worker = self.macro.thread
        self.macro.start(lambda: True)
        self.assertIs(worker, self.macro.thread)

    def test_failed_release_can_be_retried(self):
        self.keyboard.fail_release = True
        self.macro.start(lambda: True)
        wait_for(lambda: self.keyboard.held)
        self.macro.stop()
        self.macro.thread.join(1)
        self.assertTrue(self.macro.held)
        with self.assertRaises(RuntimeError):
            self.macro.start(lambda: True)
        self.keyboard.fail_release = False
        self.macro.stop()
        self.assertFalse(self.macro.held)


if __name__ == "__main__":
    unittest.main(verbosity=2)
