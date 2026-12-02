import tracemalloc
from collections import namedtuple
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

N = 100_000
Row = namedtuple("Row", "id mrn age")


class Plain:
    def __init__(self, id: int, mrn: str, age: int) -> None:
        self.id, self.mrn, self.age = id, mrn, age


class Slotted:
    __slots__ = ("id", "mrn", "age")

    def __init__(self, id: int, mrn: str, age: int) -> None:
        self.id, self.mrn, self.age = id, mrn, age


@dataclass
class DC:
    id: int
    mrn: str
    age: int


def makers() -> dict[str, Callable[[int], Any]]:
    def parts(i: int) -> tuple[int, str, int]:
        return i, f"MRN{i:06d}", 20 + i % 60  # synthetic data

    return {
        "dict": lambda i: dict(zip(("id", "mrn", "age"), parts(i))),
        "tuple": lambda i: parts(i),
        "namedtuple": lambda i: Row(*parts(i)),
        "class": lambda i: Plain(*parts(i)),
        "class + __slots__": lambda i: Slotted(*parts(i)),
        "dataclass": lambda i: DC(*parts(i)),
    }


def measure(make: Callable[[int], Any]) -> float:
    tracemalloc.start()
    data = [make(i) for i in range(N)]
    current, _peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del data
    return current / N


if __name__ == "__main__":
    for name, make in makers().items():
        per_record = measure(make)
        print(f"{name:18} {per_record:6.1f} bytes/record  ({per_record * N / 1e6:5.1f} MB for {N:,})")
