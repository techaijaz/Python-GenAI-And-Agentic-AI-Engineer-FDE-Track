"""Badi synthetic claims file ko generator pipeline se line-by-line process karna.

Chalao:  uv run day14/claims_pipeline.py [size_in_MB]     (default 100)
- File temp folder me banti hai aur ant me delete ho jaati hai (repo me nahi rehti).
- Eager version (poori file memory me) sirf <= 300 MB par chalta hai.
Data synthetic hai: koi real patient/PHI nahi.
"""

import sys
import tempfile
import time
import tracemalloc
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from itertools import batched
from pathlib import Path

PAYERS = ("AETNA", "BCBS", "CIGNA", "UHC", "MEDICARE")
CPTS = ("99213", "99214", "93000", "71046", "80053")

type Claim = tuple[str, str, str, float, str]  # (claim_id, payer, cpt, amount, status)


def make_synthetic_file(path: Path, target_mb: int) -> int:
    """claim_id,payer,cpt,amount,status. Har 100,000vi line jaan-boojh ke kharab."""
    target = target_mb * 1024 * 1024
    written = 0
    i = 0
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        while written < target:
            rows: list[str] = []
            for _ in range(10_000):
                i += 1
                if i % 100_000 == 0:
                    rows.append("garbled,line")
                    continue
                status = "DENIED" if i % 7 == 0 else ("PENDING" if i % 11 == 0 else "PAID")
                amount = 50 + (i * 37) % 900 + (i % 100) / 100
                rows.append(f"CLM{i:09d},{PAYERS[i % 5]},{CPTS[(i * 7) % 5]},{amount:.2f},{status}")
            chunk = "\n".join(rows) + "\n"
            f.write(chunk)
            written += len(chunk)
    return i


# ---------- LAZY: generator pipeline (har stage ek generator) ----------
def read_lines(path: Path) -> Iterator[str]:
    with open(path, encoding="utf-8") as f:  # file object khud lazy iterator hai
        for line in f:
            yield line.rstrip("\n")


def parse_claims(lines: Iterable[str], stats: Counter[str]) -> Iterator[Claim]:
    for line in lines:
        parts = line.split(",")
        if len(parts) != 5:
            stats["bad_lines"] += 1
            continue
        claim_id, payer, cpt, amount, status = parts
        yield claim_id, payer, cpt, float(amount), status


def only_denied(claims: Iterable[Claim]) -> Iterator[Claim]:
    return (c for c in claims if c[4] == "DENIED")


def lazy_report(path: Path) -> tuple[Counter[str], dict[str, float], Counter[str]]:
    stats: Counter[str] = Counter()
    denied_count: Counter[str] = Counter()
    denied_amount: dict[str, float] = {}
    pipeline = only_denied(parse_claims(read_lines(path), stats))
    for _, payer, _, amount, _ in pipeline:
        denied_count[payer] += 1
        denied_amount[payer] = denied_amount.get(payer, 0.0) + amount
    return denied_count, denied_amount, stats


# ---------- EAGER: poori file memory me ----------
def eager_report(path: Path) -> tuple[Counter[str], dict[str, float], Counter[str]]:
    stats: Counter[str] = Counter()
    lines = path.read_text(encoding="utf-8").splitlines()  # poori file + saari lines
    claims: list[Claim] = []
    for line in lines:
        parts = line.split(",")
        if len(parts) != 5:
            stats["bad_lines"] += 1
            continue
        claim_id, payer, cpt, amount, status = parts
        claims.append((claim_id, payer, cpt, float(amount), status))
    denied = [c for c in claims if c[4] == "DENIED"]
    denied_count: Counter[str] = Counter()
    denied_amount: dict[str, float] = {}
    for _, payer, _, amt, _ in denied:
        denied_count[payer] += 1
        denied_amount[payer] = denied_amount.get(payer, 0.0) + amt
    return denied_count, denied_amount, stats


def batches_for_llm(path: Path, size: int, limit: int) -> list[int]:
    """Denied claims ko `size` ke batches me (jaise LLM/embedding API batching). Sirf pehle `limit` batches."""
    stats: Counter[str] = Counter()
    out: list[int] = []
    for batch in batched(only_denied(parse_claims(read_lines(path), stats)), size):
        out.append(len(batch))
        if len(out) == limit:
            break  # baaki file padhi hi nahi gayi
    return out


def peak_working_set_mb() -> float | None:
    """Process ki OS-level peak memory (sirf Windows par; tracemalloc se alag, poori process ka peak)."""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes

    class Counters(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    kernel32 = ctypes.WinDLL("kernel32")
    psapi = ctypes.WinDLL("psapi")
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE  # argtypes/restype zaroori, warna call fail hota hai
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    counters = Counters()
    counters.cb = ctypes.sizeof(Counters)
    ok = psapi.GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb)
    return counters.PeakWorkingSetSize / 1e6 if ok else None


def timed[T](label: str, fn: Callable[[], T]) -> T:
    """tracemalloc ke bina (tez): sirf time + process ka OS-level peak memory."""
    t0 = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - t0
    peak = peak_working_set_mb()
    peak_text = f"{peak:.0f} MB" if peak is not None else "n/a"
    print(f"{label:6} time {elapsed:6.2f}s | process peak memory (OS) {peak_text}")
    return result


def measure[T](label: str, fn: Callable[[], T]) -> T:
    tracemalloc.start()
    t0 = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label:6} time {elapsed:6.2f}s (tracemalloc ke saath) | peak memory {peak / 1e6:9.2f} MB")
    return result


if __name__ == "__main__":
    size_mb = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "claims.csv"
        t0 = time.perf_counter()
        n = make_synthetic_file(path, size_mb)
        print(f"file: {path.stat().st_size / 1e6:.0f} MB, {n:,} lines (banane me {time.perf_counter() - t0:.1f}s)")

        if size_mb <= 300:
            e_count, e_amount, e_stats = measure("eager", lambda: eager_report(path))
            l_count, l_amount, l_stats = measure("lazy", lambda: lazy_report(path))
        else:  # bahut badi file: tracemalloc bahut slow, isliye OS-level peak
            l_count, l_amount, l_stats = timed("lazy", lambda: lazy_report(path))
        if size_mb <= 300:
            assert (e_count, e_amount, e_stats) == (l_count, l_amount, l_stats)
            print("eager aur lazy ka result same hai")
        else:
            print("(eager skip: itni badi file poori memory me nahi laate)")
        print("bad lines:", l_stats["bad_lines"])
        for payer in sorted(l_count):
            print(f"  {payer:9} denied={l_count[payer]:>8,}  amount={l_amount[payer]:>14,.2f}")

        t0 = time.perf_counter()
        sizes = batches_for_llm(path, size=50, limit=3)
        print(f"pehle 3 batches {sizes} sirf {time.perf_counter() - t0:.4f}s me (file ka sirf shuru padha)")
