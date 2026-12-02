import functools
import time


def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:  # exception aaye tab bhi time print ho
            ms = (time.perf_counter() - start) * 1000
            print(f"[timer] {func.__name__} took {ms:.1f} ms")
    return wrapper


def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[log] {func.__name__} args={args} kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"[log] {func.__name__} -> {result!r}")
        return result
    return wrapper


def retry(times=3, delay=0):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"[retry] {func.__name__} attempt {attempt}/{times} failed: {e}")
                    if attempt == times:
                        raise  # aakhri attempt: error upar jaane do
                    time.sleep(delay)
        return wrapper
    return decorator


AUDIT_TRAIL = []  # asli app me ye DB/append-only log hota


def audit_log(user):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            AUDIT_TRAIL.append((user, func.__name__, args))
            return func(*args, **kwargs)
        return wrapper
    return decorator


class FakeLLM:
    """Flaky mock: pehli `fail_first` calls fail, phir chal padta hai."""

    def __init__(self, fail_first=2):
        self.calls = 0
        self.fail_first = fail_first

    @retry(times=3)
    def call(self, prompt):
        self.calls += 1
        if self.calls <= self.fail_first:
            raise ConnectionError("503 service unavailable")
        return f"answer to: {prompt}"


@timer
@log_calls
def add(a, b):
    return a + b


@audit_log(user="dr_smith")
def read_record(patient_id):
    return {"id": patient_id, "note": "synthetic"}


add(2, 3)
print(FakeLLM(fail_first=2).call("hello"))
try:
    FakeLLM(fail_first=5).call("hello")
except ConnectionError as e:
    print("gave up:", e)
read_record(7)
read_record(9)
print(AUDIT_TRAIL)
