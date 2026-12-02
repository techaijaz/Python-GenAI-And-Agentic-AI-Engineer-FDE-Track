import ctypes
import sys
import timeit

PTR = ctypes.sizeof(ctypes.c_void_p)  # pointer size (64-bit par 8)
BASE = sys.getsizeof([])  # khaali list ka header


def capacity(lst: list[int]) -> int:
    """getsizeof se list ki asli capacity (kitne pointers ki jagah allocate hai)."""
    return (sys.getsizeof(lst) - BASE) // PTR


def cpython_formula(newsize: int) -> int:
    """CPython ka list_resize formula (3.14.6 par measured numbers se match kiya)."""
    return (newsize + (newsize >> 3) + 6) & ~3


def growth_table(n: int = 100) -> list[tuple[int, int]]:
    lst: list[int] = []
    seen = capacity(lst)
    resizes: list[tuple[int, int]] = []
    for i in range(1, n + 1):
        lst.append(i)
        cap = capacity(lst)
        if cap != seen:
            resizes.append((i, cap))
            assert cap == cpython_formula(i), (i, cap, cpython_formula(i))
            seen = cap
    return resizes


def copies_with_formula(n: int) -> int:
    cap = 0
    copied = 0
    for size in range(1, n + 1):
        if size > cap:
            copied += size - 1  # purane elements naye block me
            cap = cpython_formula(size)
    return copied


def copies_with_plus_one(n: int) -> int:
    return sum(range(n))  # har append par poori list copy


def tuple_vs_list() -> None:
    print("n    tuple  list")
    for n in (0, 1, 3, 10, 100):
        print(f"{n:<4} {sys.getsizeof(tuple(range(n))):5}  {sys.getsizeof(list(range(n))):5}")


def append_pop(lst: list[int]) -> None:
    lst.append(0)
    lst.pop()


def insert_pop(lst: list[int]) -> None:
    lst.insert(0, 0)  # shuru me daalna: baaki saare elements ek jagah khiskte hain
    lst.pop(0)


def timing() -> None:
    for n in (1_000, 10_000, 100_000):
        lst = list(range(n))
        t_app = timeit.timeit(lambda: append_pop(lst), number=2000)
        t_ins = timeit.timeit(lambda: insert_pop(lst), number=2000)
        print(f"n={n:7} append+pop {t_app * 1e3:7.2f} ms | insert(0)+pop(0) {t_ins * 1e3:8.2f} ms")


if __name__ == "__main__":
    print("empty list:", BASE, "bytes | pointer:", PTR, "bytes")
    print("resize points (append number -> nayi capacity):", growth_table())
    n = 100_000
    print(f"{n:,} appends me elements copy: formula {copies_with_formula(n):,} | +1 growth {copies_with_plus_one(n):,}")
    print(f"formula me append ka average copy: {copies_with_formula(n) / n:.1f} per append (O(1) amortized)")
    tuple_vs_list()
    timing()
