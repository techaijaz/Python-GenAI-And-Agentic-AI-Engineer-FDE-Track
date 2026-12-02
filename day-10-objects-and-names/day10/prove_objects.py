import math
import sys
from typing import Any


def describe(label: str, obj: Any) -> None:
    print(f"{label:10} type={type(obj).__name__:28} isinstance(object)={isinstance(obj, object)}")


def greet() -> str:
    return "hi"


class Encounter:
    pass


if __name__ == "__main__":
    describe("int", 42)
    describe("function", greet)
    describe("class", Encounter)
    describe("module", math)
    describe("builtin", len)
    describe("None", None)
    describe("type", type)
    print("type(type) is type:", type(type) is type)
    greet.note = "functions par attribute lag sakta hai"  # type: ignore[attr-defined]
    print(greet.__dict__)
    a: list[int] = []
    print("refcount:", sys.getrefcount(a), "(1 variable + 1 getrefcount ka argument)")
