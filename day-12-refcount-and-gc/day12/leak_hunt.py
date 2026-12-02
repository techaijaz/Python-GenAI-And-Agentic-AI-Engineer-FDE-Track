import gc
import tracemalloc

_seen_requests: list["Request"] = []  # BUG: global list, kabhi saaf nahi hoti


class Request:
    def __init__(self, i: int) -> None:
        self.i = i
        self.payload = bytearray(1000)  # ~1 KB, har request ka alag


def handle(i: int) -> None:
    req = Request(i)
    _seen_requests.append(req)  # "debug ke liye" rakha aur bhool gaye


if __name__ == "__main__":
    tracemalloc.start()
    for i in range(500):
        handle(i)
    snap1 = tracemalloc.take_snapshot()
    for i in range(500, 1500):
        handle(i)
    snap2 = tracemalloc.take_snapshot()

    print("snapshot compare (sabse zyada badhne wali lines):")
    for stat in snap2.compare_to(snap1, "lineno")[:2]:
        print(" ", stat)

    holder = _seen_requests[0]
    print("kaun pakde hai? referrers:", [type(x).__name__ for x in gc.get_referrers(holder)])
