import sys
from typing import Any


def deep_size(obj: Any, seen: set[int] | None = None) -> int:
    """getsizeof sirf object ka apna size deta hai; ye andar ke items bhi jodta hai."""
    seen = set() if seen is None else seen
    if id(obj) in seen:
        return 0
    seen.add(id(obj))
    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        size += sum(deep_size(k, seen) + deep_size(v, seen) for k, v in obj.items())
    elif isinstance(obj, (list, tuple, set, frozenset)):
        size += sum(deep_size(item, seen) for item in obj)
    return size


if __name__ == "__main__":
    samples: list[tuple[str, Any]] = [
        ("None", None), ("int 0", 0), ("int 2**30", 2**30), ("int 10**100", 10**100),
        ("float", 1.5), ("str ''", ""), ("str 'a'", "a"), ("str 'é'", "é"), ("str '😀'", "😀"),
        ("list []", []), ("list [1,2,3]", [1, 2, 3]), ("tuple (1,2,3)", (1, 2, 3)),
        ("dict {}", {}), ("dict 3 keys", {"a": 1, "b": 2, "c": 3}), ("object()", object()),
    ]
    for label, value in samples:
        print(f"{label:16} {sys.getsizeof(value):4} bytes")
    record = {"mrn": "P001", "name": "SYN, JOHN", "age": 54}
    print("record shallow:", sys.getsizeof(record), "deep:", deep_size(record))
