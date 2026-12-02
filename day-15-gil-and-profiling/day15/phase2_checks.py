"""Phase 2 (Day 9-15) revision: har din ka ek runnable check. Fail hua to AssertionError."""

import copy
import dis
import gc
import inspect
import sys
import weakref
from collections.abc import Generator


def check_day9_bytecode() -> None:
    code = compile("x = 24 * 60 * 60", "<demo>", "exec")
    assert 86400 in code.co_consts, "constant folding compile time par hona chahiye"
    ops = {i.opname for i in dis.get_instructions(code)}
    assert "STORE_NAME" in ops and "RETURN_VALUE" in ops


def check_day10_names_and_objects() -> None:
    a = [1, [2, 3]]
    b = a
    assert b is a  # binding, copy nahi
    shallow = copy.copy(a)
    deep = copy.deepcopy(a)
    assert shallow[1] is a[1] and deep[1] is not a[1]


def make_int(n: int) -> int:
    return int(str(n))  # runtime par banta hai


def check_day11_memory() -> None:
    assert make_int(256) is make_int(256)  # small int cache [-5, 256]
    assert make_int(257) is not make_int(257)
    s1 = "".join(["hel", "lo"])
    assert sys.intern(s1) is sys.intern("hello")


class Node:
    def __init__(self) -> None:
        self.other: Node | None = None


def check_day12_refcount_and_gc() -> None:
    gc.collect()
    gc.disable()
    try:
        a, b = Node(), Node()
        a.other, b.other = b, a
        probe = weakref.ref(a)
        del a, b
        assert probe() is not None  # cycle: refcount 0 nahi hua
        gc.collect()
        assert probe() is None  # GC ne cycle free kiya
    finally:
        gc.enable()


def check_day13_containers() -> None:
    lst: list[int] = []
    base = sys.getsizeof([])
    last_cap = 0
    for i in range(1, 100):
        lst.append(i)
        cap = (sys.getsizeof(lst) - base) // 8
        if cap != last_cap:  # resize hua: capacity formula se match honi chahiye
            assert cap == (i + (i >> 3) + 6) & ~3, (i, cap)
            last_cap = cap
    try:
        hash([1])
    except TypeError:
        pass
    else:
        raise AssertionError("list hashable nahi honi chahiye")
    assert {1: "a", True: "b", 1.0: "c"} == {1: "c"}


def squares() -> Generator[int, None, None]:
    n = 0
    while True:
        yield n * n
        n += 1


def check_day14_generators() -> None:
    g = squares()
    assert inspect.getgeneratorstate(g) == "GEN_CREATED"
    assert next(g) == 0 and next(g) == 1
    assert sys.getsizeof(g) < 300  # infinite sequence, par object chhota
    g.close()


def check_day15_gil() -> None:
    assert isinstance(sys._is_gil_enabled(), bool)
    assert sys.getswitchinterval() > 0


if __name__ == "__main__":
    checks = [
        check_day9_bytecode,
        check_day10_names_and_objects,
        check_day11_memory,
        check_day12_refcount_and_gc,
        check_day13_containers,
        check_day14_generators,
        check_day15_gil,
    ]
    for check in checks:
        check()
        print("ok  ", check.__name__)
    print("Phase 2 ke saare checks pass")
