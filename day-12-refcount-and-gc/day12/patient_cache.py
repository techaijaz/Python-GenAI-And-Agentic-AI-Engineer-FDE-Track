import tracemalloc
import weakref
from collections.abc import Callable
from functools import lru_cache


class PatientRecord:
    def __init__(self, mrn: str) -> None:
        self.mrn = mrn
        self.notes = [f"synthetic note {i} for {mrn}" for i in range(200)]  # kuch KB ka payload


class LeakyCache:
    """Strong reference: entry kabhi nahi hatti."""

    def __init__(self) -> None:
        self._data: dict[str, PatientRecord] = {}

    def get(self, mrn: str) -> PatientRecord:
        if mrn not in self._data:
            self._data[mrn] = PatientRecord(mrn)
        return self._data[mrn]


class WeakCache:
    """Weak reference: record tabhi tak jab tak koi aur use pakde hai."""

    def __init__(self) -> None:
        self._data: weakref.WeakValueDictionary[str, PatientRecord] = weakref.WeakValueDictionary()

    def get(self, mrn: str) -> PatientRecord:
        rec = self._data.get(mrn)
        if rec is None:
            rec = PatientRecord(mrn)
            self._data[mrn] = rec
        return rec

    def __len__(self) -> int:
        return len(self._data)


def handle_requests(get: Callable[[str], PatientRecord], n: int) -> None:
    for i in range(n):
        rec = get(f"SYN-{i:05d}")  # har request alag patient
        _ = len(rec.notes)  # kuch kaam, phir rec chhoot jaata hai


def measure(label: str, get: Callable[[str], PatientRecord], n: int = 2000) -> None:
    tracemalloc.start()
    handle_requests(get, n)
    current, _peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label:22} {current / 1e6:7.2f} MB baad me")


if __name__ == "__main__":
    leaky, weak = LeakyCache(), WeakCache()
    measure("LeakyCache (strong)", leaky.get)
    measure("WeakCache (weakref)", weak.get)
    print("WeakCache me entries bachi:", len(weak))

    # identity map: jab tak koi record pakde hai, dobara wahi object milta hai
    held = weak.get("SYN-00001")
    print("same object milta hai:", weak.get("SYN-00001") is held, "| entries:", len(weak))

    # bounded cache chahiye to LRU (cache ka size limit ke saath)
    @lru_cache(maxsize=100)
    def lru_get(mrn: str) -> PatientRecord:
        return PatientRecord(mrn)

    measure("lru_cache(maxsize=100)", lru_get)
