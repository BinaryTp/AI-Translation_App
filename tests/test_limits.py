import threading

from translator.limits import RateLimiter


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def test_allows_up_to_the_limit_then_blocks():
    limiter = RateLimiter([(2, 60)], clock=FakeClock())
    assert limiter.try_acquire()
    assert limiter.try_acquire()
    assert not limiter.try_acquire()


def test_window_slides_over_time():
    clock = FakeClock()
    limiter = RateLimiter([(1, 60)], clock=clock)
    assert limiter.try_acquire()
    clock.now = 59
    assert not limiter.try_acquire()
    clock.now = 60
    assert limiter.try_acquire()


def test_every_window_must_have_room():
    clock = FakeClock()
    limiter = RateLimiter([(2, 60), (3, 3600)], clock=clock)
    assert limiter.try_acquire()
    assert limiter.try_acquire()
    clock.now = 61  # minute window has room again...
    assert limiter.try_acquire()
    assert not limiter.try_acquire()  # ...but the hourly cap of 3 is reached
    clock.now = 3601
    assert limiter.try_acquire()


def test_blocked_attempts_are_not_counted():
    clock = FakeClock()
    limiter = RateLimiter([(1, 60)], clock=clock)
    limiter.try_acquire()
    for _ in range(5):
        limiter.try_acquire()  # all refused
    clock.now = 60
    assert limiter.try_acquire()


def test_retry_after():
    clock = FakeClock()
    limiter = RateLimiter([(2, 60), (3, 3600)], clock=clock)
    assert limiter.retry_after() == 0
    limiter.try_acquire()
    clock.now = 10
    limiter.try_acquire()
    assert limiter.retry_after() == 50  # first call leaves the minute at t=60
    clock.now = 61
    limiter.try_acquire()
    assert limiter.retry_after() == 3600 - 61  # hourly cap: wait for t=3600


def test_thread_safe():
    limiter = RateLimiter([(100, 60)])
    results = []

    def worker():
        for _ in range(50):
            results.append(limiter.try_acquire())

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert results.count(True) == 100
