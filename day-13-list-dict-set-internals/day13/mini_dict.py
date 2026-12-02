from collections.abc import Hashable, Iterator
from typing import Any

EMPTY, DUMMY = -1, -2


class MiniDict:
    """CPython compact dict ka chhota model: indices array + entries array.

    - indices: hash table (slot -> entries ka index, ya EMPTY/DUMMY)
    - entries: insertion order me (hash, key, value)
    Sirf samajhne ke liye; asli dict C me hai aur bahut optimized.
    """

    def __init__(self) -> None:
        self.indices: list[int] = [EMPTY] * 8
        self.entries: list[tuple[int, Any, Any] | None] = []
        self.used = 0

    def _probe(self, key: Hashable, h: int) -> tuple[int, int | None]:
        """(slot, entries-index ya None). CPython jaisa probing: perturb se slots badalte hain."""
        mask = len(self.indices) - 1
        i = h & mask
        perturb = h & 0xFFFFFFFFFFFFFFFF
        first_dummy = -1
        while True:
            ix = self.indices[i]
            if ix == EMPTY:
                return (first_dummy if first_dummy >= 0 else i), None
            if ix == DUMMY:
                if first_dummy < 0:
                    first_dummy = i
            else:
                entry = self.entries[ix]
                assert entry is not None
                eh, ek, _ = entry
                if eh == h and (ek is key or ek == key):  # pehle hash, phir ==
                    return i, ix
            perturb >>= 5
            i = (5 * i + perturb + 1) & mask

    def _resize(self) -> None:
        live = [e for e in self.entries if e is not None]
        size = 8
        while size < (len(live) + 1) * 3:  # CPython jaisa: naya size ~3x used, power of 2
            size *= 2
        self.indices = [EMPTY] * size
        self.entries = []
        self.used = 0
        for h, k, v in live:
            slot, _ = self._probe(k, h)
            self.indices[slot] = len(self.entries)
            self.entries.append((h, k, v))
            self.used += 1

    def __setitem__(self, key: Hashable, value: Any) -> None:
        h = hash(key)
        slot, ix = self._probe(key, h)
        if ix is not None:
            self.entries[ix] = (h, key, value)
            return
        if (len(self.entries) + 1) * 3 > len(self.indices) * 2:  # 2/3 load se zyada
            self._resize()
            slot, _ = self._probe(key, h)
        self.indices[slot] = len(self.entries)
        self.entries.append((h, key, value))
        self.used += 1

    def __getitem__(self, key: Hashable) -> Any:
        _, ix = self._probe(key, hash(key))
        if ix is None:
            raise KeyError(key)
        entry = self.entries[ix]
        assert entry is not None
        return entry[2]

    def __delitem__(self, key: Hashable) -> None:
        slot, ix = self._probe(key, hash(key))
        if ix is None:
            raise KeyError(key)
        self.indices[slot] = DUMMY  # tombstone: probe chain na tute
        self.entries[ix] = None
        self.used -= 1

    def __len__(self) -> int:
        return self.used

    def __iter__(self) -> Iterator[Any]:
        for e in self.entries:
            if e is not None:
                yield e[1]


if __name__ == "__main__":
    d = MiniDict()
    ref: dict[Any, Any] = {}
    for i, k in enumerate(["P001", "P002", "P003", 7, 7.5, ("a", 1), "P004", "P005", "P006", "P007"]):
        d[k] = i
        ref[k] = i
    del d["P002"]
    del ref["P002"]
    d["P002"] = 99  # delete ke baad wapas daalo: ab aakhir me aayega
    ref["P002"] = 99
    assert list(d) == list(ref), (list(d), list(ref))
    assert all(d[k] == ref[k] for k in ref) and len(d) == len(ref)
    print("insertion order:", list(d))
    print("table size:", len(d.indices), "| entries array (tombstone dikhega):", len(d.entries), "| live:", len(d))
    print("indices:", d.indices)
    print("MiniDict asli dict ke saath match karta hai")
