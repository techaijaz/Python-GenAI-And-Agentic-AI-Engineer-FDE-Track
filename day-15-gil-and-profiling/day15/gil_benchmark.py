"""Same task: sequential vs threads vs processes (CPU-bound aur IO-bound).

Chalao:  uv run day15/gil_benchmark.py
Windows par process "spawn" hota hai, isliye main block ka guard zaroori hai (Day 7: __name__ == "__main__").
Numbers is machine ke hain; trend (kaun kab jeetta hai) seekho.
"""

import asyncio
import hashlib
import os
import sys
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

CPU_N = 15_000_000  # ek CPU task me loop ki ginti (itna bada ki process startup ka kharcha dab jaye)


def cpu_task(n: int = CPU_N) -> int:
    """Pure-Python CPU kaam: claims parsing jaisa (bytecode chalta rehta hai, GIL pakda rehta hai)."""
    total = 0
    for i in range(n):
        total += i * i % 7
    return total


def fake_llm_call(delay: float = 0.5) -> str:
    """IO-bound: LLM/network ka wait (time.sleep GIL chhod deta hai)."""
    time.sleep(delay)
    return "ok"


def noop() -> None:
    pass


def call(fn: Callable[[], object]) -> object:
    return fn()


def sha256_of(buf: bytes) -> str:
    return hashlib.sha256(buf).hexdigest()  # C code, bade buffer par GIL chhod deta hai


def process_startup_cost(k: int) -> float:
    """Khaali kaam par bhi process pool shuru karne ka kharcha (Windows spawn par bada)."""
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=k) as ex:
        list(ex.map(call, [noop] * k))
    return time.perf_counter() - t0


def sequential(fn: Callable[[], object], k: int) -> float:
    t0 = time.perf_counter()
    for _ in range(k):
        fn()
    return time.perf_counter() - t0


def with_threads(fn: Callable[[], object], k: int) -> float:
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=k) as ex:
        list(ex.map(call, [fn] * k))
    return time.perf_counter() - t0


def with_processes(fn: Callable[[], object], k: int) -> float:
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=k) as ex:
        list(ex.map(call, [fn] * k))  # fn module-level hona chahiye (pickle)
    return time.perf_counter() - t0


async def with_asyncio(k: int) -> float:
    async def one() -> str:
        await asyncio.sleep(0.5)
        return "ok"

    t0 = time.perf_counter()
    await asyncio.gather(*(one() for _ in range(k)))
    return time.perf_counter() - t0


def report(label: str, fn: Callable[[], object], k: int, procs: bool = True) -> None:
    s = sequential(fn, k)
    th = with_threads(fn, k)
    line = f"  sequential {s:5.2f}s | threads {th:5.2f}s ({s / th:4.2f}x)"
    if procs:
        pr = with_processes(fn, k)
        line += f" | processes {pr:5.2f}s ({s / pr:4.2f}x)"
    print(label)
    print(line)


if __name__ == "__main__":
    print(f"Python {sys.version.split()[0]} | GIL enabled: {sys._is_gil_enabled()} | CPUs: {os.cpu_count()} | switch interval: {sys.getswitchinterval()}s")
    print(f"khaali kaam par 4 processes ka pool: {process_startup_cost(4):.2f}s (sirf startup + shutdown)")

    report("CPU-bound (pure Python loop) x4", cpu_task, 4)
    report("IO-bound (FakeLLM, 0.5s wait) x8", fake_llm_call, 8)
    print(f"  asyncio.gather x8: {asyncio.run(with_asyncio(8)):.2f}s")

    big = os.urandom(50_000_000)  # worker processes me ye dobara na bane, isliye main ke andar
    report("C-extension (sha256 of 50MB) x4", lambda: sha256_of(big), 4, procs=False)
