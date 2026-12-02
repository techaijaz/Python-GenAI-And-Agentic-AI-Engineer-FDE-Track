import sys


def make_int(n: int) -> int:
    return int(str(n))  # runtime par banta hai, compile-time constant nahi


def make_str(*parts: str) -> str:
    return "".join(parts)


def small_ints() -> None:
    print("runtime ints (is):")
    for n in (-6, -5, 0, 256, 257, 1000):
        print(f"  {n:5} -> {make_int(n) is make_int(n)}")
    a = 257
    b = 257
    print("same code block me 257:", a is b, "(compiler ne ek hi constant bana diya)")


def strings() -> None:
    s1 = make_str("hel", "lo")
    s2 = "hello"
    print("runtime 'hello' is literal:", s1 is s2, "| ==:", s1 == s2)
    print("sys.intern(runtime) is literal:", sys.intern(s1) is s2)
    t1 = make_str("hello", " ", "world")
    t2 = make_str("hello", " ", "world")
    print("runtime 'hello world' x2:", t1 is t2, "| after intern:", sys.intern(t1) is sys.intern(t2))
    ns1: dict[str, object] = {}
    ns2: dict[str, object] = {}
    exec("v = 'hello world'", ns1)
    exec("v = 'hello world'", ns2)
    print("alag compile, space wali string:", ns1["v"] is ns2["v"])
    exec("v = 'hello'", ns1)
    exec("v = 'hello'", ns2)
    print("alag compile, identifier-jaisi string:", ns1["v"] is ns2["v"])


def folding() -> None:
    def day_seconds() -> int:
        return 24 * 60 * 60

    def big_repeat() -> tuple[str, str]:
        return "x" * 5, "x" * 5000

    print("24*60*60 consts:", day_seconds.__code__.co_consts)
    consts = big_repeat.__code__.co_consts
    print("'x'*5 compile time par fold hua:", "xxxxx" in consts)
    print("'x'*5000 fold hua:", any(isinstance(c, str) and len(c) == 5000 for c in consts), "(limit ke upar, runtime par banega)")


if __name__ == "__main__":
    small_ints()
    strings()
    folding()
