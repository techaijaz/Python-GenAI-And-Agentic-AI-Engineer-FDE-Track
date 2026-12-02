import gc
import sys
import weakref
from typing import Any


class Node:
    def __init__(self, name: str) -> None:
        self.name = name
        self.other: Node | None = None

    def __del__(self) -> None:
        print(f"  __del__ {self.name}")


def cycle_demo() -> None:
    gc.collect()  # pehle ka kachra saaf, taaki neeche ka count sirf hamare cycle ka ho
    gc.disable()  # automatic GC band, taaki refcount ki limit saaf dikhe
    try:
        n1, n2 = Node("n1"), Node("n2")
        n1.other, n2.other = n2, n1  # cycle: n1 -> n2 -> n1
        probe = weakref.ref(n1)  # weakref refcount nahi badhata
        print("refcount n1:", sys.getrefcount(n1), "(naam + n2.other + argument; function ke andar 3.14 me ek kam dikh sakta hai)")
        del n1, n2
        print("del ke baad zinda?", probe() is not None, "<- refcount 0 nahi hua, cycle ki wajah se")
        found = gc.collect()
        print("gc.collect() ne mile unreachable objects:", found, "| zinda?", probe() is not None)
    finally:
        gc.enable()


def gc_info() -> None:
    print("threshold:", gc.get_threshold(), "| count:", gc.get_count(), "| enabled:", gc.isenabled())
    stats: list[dict[str, Any]] = gc.get_stats()
    for gen, s in enumerate(stats):
        print(f"  gen{gen}: {s}")
    print("tracked? []:", gc.is_tracked([]), "| 1:", gc.is_tracked(1), "| 'abc':", gc.is_tracked("abc"),
          "| (1, 2):", gc.is_tracked((1, 2)), "| (1, []):", gc.is_tracked((1, [])))


if __name__ == "__main__":
    cycle_demo()
    gc_info()
