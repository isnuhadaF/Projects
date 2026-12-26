import unittest

from siem.limiter import LoginLimiter


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class TestLoginLimiter(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FakeClock()
        self.limiter = LoginLimiter(max_failures=3, window_seconds=60, clock=self.clock)

    def test_not_blocked_at_start(self) -> None:
        self.assertFalse(self.limiter.is_blocked("1.2.3.4"))

    def test_two_failures_are_allowed(self) -> None:
        for _ in range(2):
            self.limiter.record_failure("1.2.3.4")
        self.assertFalse(self.limiter.is_blocked("1.2.3.4"))

    def test_blocked_after_max_failures(self) -> None:
        for _ in range(3):
            self.limiter.record_failure("1.2.3.4")
        self.assertTrue(self.limiter.is_blocked("1.2.3.4"))

    def test_block_expires_after_window(self) -> None:
        for _ in range(3):
            self.limiter.record_failure("1.2.3.4")
        self.clock.now = 61
        self.assertFalse(self.limiter.is_blocked("1.2.3.4"))

    def test_reset_clears_failures(self) -> None:
        for _ in range(3):
            self.limiter.record_failure("1.2.3.4")
        self.limiter.reset("1.2.3.4")
        self.assertFalse(self.limiter.is_blocked("1.2.3.4"))

    def test_addresses_are_independent(self) -> None:
        for _ in range(3):
            self.limiter.record_failure("1.2.3.4")
        self.assertFalse(self.limiter.is_blocked("5.6.7.8"))