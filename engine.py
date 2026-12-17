"""Z-only macro engine. All timing values are in milliseconds."""

import random
import threading
import time

MIN_INTERVAL_MS = 111  # Time from one key-down to the next.
MAX_INTERVAL_MS = 143
MIN_HOLD_MS = 40       # Time from key-down to key-up.
MAX_HOLD_MS = 75


def choose_timing():
    """Choose a new interval and hold duration for each press."""
    interval = random.randint(MIN_INTERVAL_MS, MAX_INTERVAL_MS)
    hold = random.randint(MIN_HOLD_MS, MAX_HOLD_MS)
    return interval / 1000, hold / 1000


class Macro:
    def __init__(self, keyboard):
        self.keyboard = keyboard
        self.stop_event = threading.Event()
        self.thread = None
        self.held = False
        self.status = "Not Started"

    @property
    def running(self):
        return self.thread is not None and self.thread.is_alive()

    def start(self):
        """Start one worker; never start a second overlapping worker."""
        if self.running:
            return
        if self.held:
            raise RuntimeError("A previous Z release failed. Press Stop to retry.")
        self.stop_event.clear()
        self.status = "Running"
        self.thread = threading.Thread(
            target=self._run, daemon=True
        )
        self.thread.start()

    def stop(self):
        """Interrupt the worker, including any current wait."""
        self.stop_event.set()
        if not self.running and self.held:
            try:
                self._release()
                self.status = "Stopped"
            except Exception as error:
                self.status = f"Release failed: {error}"
        elif not self.running:
            self.status = "Stopped"

    def _release(self):
        """Release Z and retry transient errors before reporting failure."""
        if not self.held:
            return
        error = None
        for _ in range(3):
            try:
                self.keyboard.up()
                self.held = False
                return
            except Exception as exc:
                error = exc
        raise RuntimeError(f"Could not release Z: {error}")

    def _wait_until(self, deadline):
        """Wait until the deadline or until Stop interrupts the wait."""
        remaining = max(0, deadline - time.perf_counter())
        return not self.stop_event.wait(remaining)

    def _run(self):
        try:
            while not self.stop_event.is_set():
                interval, hold = choose_timing()
                # Mark Z as needing release before attempting key-down.
                self.held = True
                self.keyboard.down()
                pressed_at = time.perf_counter()

                # Release immediately if Stop is pressed.
                try:
                    keep_running = self._wait_until(pressed_at + hold)
                finally:
                    self._release()

                # The interval includes the hold duration.
                if not keep_running or not self._wait_until(
                    pressed_at + interval
                ):
                    break
            self.status = "Stopped"
        except Exception as error:
            self.status = f"Error: {error}"
        finally:
            # Also attempt cleanup if key-down itself raised an exception.
            try:
                self._release()
            except Exception as error:
                self.status = f"Release failed: {error}"
