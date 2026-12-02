"""GIL race condition se nahi bachata: read-modify-write ke beech switch ho jaye to update kho jaata hai."""

import sys
import threading
import time

THREADS = 4
PER_THREAD = 100_000


def noop() -> None:
    pass


def run(use_lock: bool, gap: str | None) -> int:
    counter = [0]
    lock = threading.Lock()

    def worker() -> None:
        for _ in range(PER_THREAD):
            if use_lock:
                lock.acquire()
            tmp = counter[0]  # read
            if gap == "sleep0":
                time.sleep(0)  # thread switch ki dawat
            elif gap == "call":
                noop()  # function call: switch ka mauka
            counter[0] = tmp + 1  # write
            if use_lock:
                lock.release()

    threads = [threading.Thread(target=worker) for _ in range(THREADS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return counter[0]


if __name__ == "__main__":
    expected = THREADS * PER_THREAD
    print("expected:", expected)
    print("beech me kuch nahi        :", run(False, None))
    print("beech me function call    :", run(False, "call"))
    print("beech me time.sleep(0)    :", run(False, "sleep0"))
    sys.setswitchinterval(1e-6)
    print("switch interval 1e-6 + call:", run(False, "call"))
    sys.setswitchinterval(0.005)
    print("Lock ke saath (sleep(0))  :", run(True, "sleep0"))
