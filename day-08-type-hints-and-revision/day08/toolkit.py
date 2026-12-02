# Day 6 decorator toolkit, ab type-annotated (ParamSpec + generics)
import functools
import time
from collections.abc import Callable


def timer[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            ms = (time.perf_counter() - start) * 1000
            print(f"[timer] {func.__name__} took {ms:.1f} ms")
    return wrapper


def log_calls[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"[log] {func.__name__} args={args} kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"[log] {func.__name__} -> {result!r}")
        return result
    return wrapper


def retry[**P, R](times: int = 3, delay: float = 0) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"[retry] {func.__name__} attempt {attempt}/{times} failed: {e}")
                    if attempt == times:
                        raise
                    time.sleep(delay)
            raise AssertionError("unreachable: times >= 1 chahiye")  # mypy ko loop ke baad ka path band karna
        return wrapper
    return decorator


AUDIT_TRAIL: list[tuple[str, str, tuple[object, ...]]] = []


def audit_log[**P, R](user: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            AUDIT_TRAIL.append((user, func.__name__, args))
            return func(*args, **kwargs)
        return wrapper
    return decorator


class FakeLLM:
    def __init__(self, fail_first: int = 2) -> None:
        self.calls = 0
        self.fail_first = fail_first

    @retry(times=3)
    def call(self, prompt: str) -> str:
        self.calls += 1
        if self.calls <= self.fail_first:
            raise ConnectionError("503 service unavailable")
        return f"answer to: {prompt}"


@timer
@log_calls
def add(a: int, b: int) -> int:
    return a + b


@audit_log(user="dr_smith")
def read_record(patient_id: int) -> dict[str, object]:
    return {"id": patient_id, "note": "synthetic"}


if __name__ == "__main__":
    add(2, 3)
    print(FakeLLM(fail_first=2).call("hello"))
    read_record(7)
    print(AUDIT_TRAIL)
