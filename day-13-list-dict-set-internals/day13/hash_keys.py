import timeit
from dataclasses import dataclass


class EqOnly:
    """__eq__ likha, __hash__ nahi: Python __hash__ = None kar deta hai."""

    def __init__(self, mrn: str) -> None:
        self.mrn = mrn

    def __eq__(self, other: object) -> bool:
        return isinstance(other, EqOnly) and self.mrn == other.mrn


class Plain:
    def __init__(self, mrn: str) -> None:
        self.mrn = mrn


class GoodKey:
    """Immutable MRN par hash + eq (contract: a == b to hash(a) == hash(b))."""

    def __init__(self, mrn: str) -> None:
        self._mrn = mrn

    def __eq__(self, other: object) -> bool:
        return isinstance(other, GoodKey) and self._mrn == other._mrn

    def __hash__(self) -> int:
        return hash(self._mrn)


class MutableKey:
    """Bug: hash mutable field par."""

    def __init__(self, mrn: str) -> None:
        self.mrn = mrn

    def __eq__(self, other: object) -> bool:
        return isinstance(other, MutableKey) and self.mrn == other.mrn

    def __hash__(self) -> int:
        return hash(self.mrn)


class BadContract:
    """Bug: equal objects, alag hash."""

    def __init__(self, mrn: str) -> None:
        self.mrn = mrn

    def __eq__(self, other: object) -> bool:
        return isinstance(other, BadContract) and self.mrn == other.mrn

    def __hash__(self) -> int:
        return id(self)


class ConstHash:
    """Bug (performance): sab ka ek hi hash, har lookup O(n)."""

    def __init__(self, v: int) -> None:
        self.v = v

    def __eq__(self, other: object) -> bool:
        return isinstance(other, ConstHash) and self.v == other.v

    def __hash__(self) -> int:
        return 1


@dataclass
class DataDefault:
    mrn: str


@dataclass(frozen=True)
class DataFrozen:
    mrn: str


def demo() -> None:
    print("1 EqOnly.__hash__:", EqOnly.__hash__)
    try:
        {EqOnly("A"): 1}
    except TypeError as e:
        print("  TypeError:", e)

    a, b = Plain("A"), Plain("A")
    print("2 default (identity):", "a == b:", a == b, "| set size:", len({a, b}))

    x, y = GoodKey("A"), GoodKey("A")
    print("3 GoodKey:", x == y, hash(x) == hash(y), len({x, y}), {x: "record"}[y])

    k = MutableKey("A")
    store = {k: "record"}
    k.mrn = "B"
    print("4 mutable key:", store.get(k), store.get(MutableKey("A")), "| len:", len(store), "(key dict me hai par khoyi hui)")

    print("5 bad contract:", BadContract("A") in {BadContract("A")}, "(equal hai par milta nahi)")

    print("6 constant hash (set banane ka time):")
    for n in (500, 1000, 2000):
        t_bad = timeit.timeit(lambda: {ConstHash(i) for i in range(n)}, number=1)
        t_good = timeit.timeit(lambda: {GoodKey(str(i)) for i in range(n)}, number=1)
        print(f"   n={n:5} const-hash {t_bad * 1e3:8.1f} ms | good hash {t_good * 1e3:6.2f} ms")

    print("7 dataclass:", "default __hash__ =", DataDefault.__hash__,
          "| frozen hashable:", hash(DataFrozen("A")) == hash(DataFrozen("A")))

    visits = {("P001", "2025-01-05"): "enc1"}  # tuple key: immutable items to chalta hai
    print("8 tuple key:", visits[("P001", "2025-01-05")])
    try:
        {("P001", ["x"]): 1}
    except TypeError as e:
        print("   tuple me list ho to:", e)


if __name__ == "__main__":
    demo()
