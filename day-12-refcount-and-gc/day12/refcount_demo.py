import sys


class Rec:
    def __init__(self, name: str) -> None:
        self.name = name

    def __del__(self) -> None:
        print(f"  __del__ {self.name}")


def main() -> None:
    r = Rec("A")
    # dhyan: sirf BADLAAV dekho (+1 har naye holder par), absolute number nahi
    # (getrefcount ka apna argument bhi ginta hai, aur 3.14 me function ke andar ek kam dikh sakta hai)
    print("naam r:", sys.getrefcount(r))
    holder = [r]
    print("list me daala:", sys.getrefcount(r))
    registry = {"k": r}
    print("dict me daala:", sys.getrefcount(r))
    del holder
    print("list hatai:", sys.getrefcount(r))
    registry.clear()
    print("dict saaf:", sys.getrefcount(r))

    alias = r
    del r  # naam hata, object nahi
    print("del r ke baad alias zinda:", alias.name)
    print("del alias ->")
    del alias  # refcount 0 -> turant __del__

    print("rebind:")
    x: Rec | None = Rec("B")
    x = Rec("C")  # B ka refcount 0
    print("x ab C hai:", x.name)
    x = None

    def scope() -> None:
        _t = Rec("D")
        print("  scope ke andar")

    print("function scope:")
    scope()
    print("scope khatam hua")


if __name__ == "__main__":
    main()
