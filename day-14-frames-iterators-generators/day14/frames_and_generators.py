import inspect
import sys
from collections.abc import Generator, Iterator
from types import FrameType, GeneratorType
from typing import Any, cast


def frame_chain() -> list[tuple[str, int]]:
    """Abhi ke frame se upar tak call stack (f_back chain)."""
    chain: list[tuple[str, int]] = []
    f: FrameType | None = sys._getframe()
    while f is not None:
        chain.append((f.f_code.co_name, f.f_lineno))
        f = f.f_back
    return chain


def level_b() -> list[tuple[str, int]]:
    return frame_chain()


def level_a() -> list[tuple[str, int]]:
    return level_b()


def recursion_depth_reached() -> int:
    depth = 0

    def probe(n: int) -> None:
        nonlocal depth
        depth = n
        probe(n + 1)

    try:
        probe(0)
    except RecursionError:
        pass
    return depth


class Countdown:
    """Iterator protocol haath se: __iter__ (self) + __next__ (StopIteration)."""

    def __init__(self, n: int) -> None:
        self.n = n

    def __iter__(self) -> "Countdown":
        return self

    def __next__(self) -> int:
        if self.n <= 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1


class Reusable:
    """Iterable (har __iter__ par naya iterator), isliye do baar chal sakta hai."""

    def __init__(self, n: int) -> None:
        self.n = n

    def __iter__(self) -> Iterator[int]:
        return iter(range(self.n, 0, -1))


def two_step() -> Generator[int, str, str]:
    """yield expression se value andar bhi aati hai (send)."""
    got = yield 1
    print("   andar mila:", got)
    got = yield 2
    print("   andar mila:", got)
    return "done"


def running_average() -> Generator[float, float, None]:
    """send() wala coroutine-style generator: har send par naya average."""
    total = 0.0
    count = 0
    average = 0.0
    while True:
        value = yield average
        total += value
        count += 1
        average = total / count


def flatten(nested: list[Any]) -> Iterator[Any]:
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)  # inner generator ko delegate
        else:
            yield item


def guarded() -> Generator[int, None, None]:
    try:
        yield 1
        yield 2
    finally:
        print("   cleanup chala (close() ya khatam hone par)")


if __name__ == "__main__":
    print("1 frame chain:", level_a())
    print("2 recursion limit:", sys.getrecursionlimit(), "| asal depth jahan RecursionError aaya:", recursion_depth_reached())

    print("3 iterator protocol:")
    lst_it = iter([10, 20])
    print("   iter(it) is it:", iter(lst_it) is lst_it, "| next:", next(lst_it), next(lst_it))
    c = Countdown(2)
    print("   Countdown list:", list(c), "dobara:", list(c), "(iterator ek baar chalta hai)")
    r = Reusable(3)
    print("   Reusable:", list(r), list(r))

    print("4 generator states + send:")
    g = two_step()
    print("  ", inspect.getgeneratorstate(g))
    first = next(g)
    frame = cast(GeneratorType[int, str, str], g).gi_frame
    print("   next ->", first, inspect.getgeneratorstate(g), "| gi_frame.f_back:", frame.f_back if frame else None)
    print("   send('A') ->", g.send("A"))
    try:
        g.send("B")
    except StopIteration as e:
        print("   StopIteration.value:", e.value, inspect.getgeneratorstate(g))

    avg = running_average()
    next(avg)  # pehle priming
    print("5 running average:", [round(avg.send(v), 2) for v in (10, 20, 60)])

    print("6 yield from flatten:", list(flatten([1, [2, [3, 4]], 5])))

    print("7 close() par finally:")
    gg = guarded()
    print("   first:", next(gg))
    gg.close()
    print("  ", inspect.getgeneratorstate(gg))
