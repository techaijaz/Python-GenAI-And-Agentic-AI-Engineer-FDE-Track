import ast
import dis
import timeit
from pathlib import Path

from bp import classify_blood_pressure

HERE = Path(__file__).resolve().parent


def show_ast() -> None:
    tree = ast.parse((HERE / "bp.py").read_text(encoding="utf-8"))
    print(ast.dump(tree.body[0], indent=1))


def show_bytecode() -> None:
    dis.dis(classify_blood_pressure)
    code = classify_blood_pressure.__code__
    print("varnames:", code.co_varnames, "consts:", code.co_consts)


def loop_append(n: int) -> list[int]:
    out: list[int] = []
    for i in range(n):
        out.append(i * 2)
    return out


def comprehension(n: int) -> list[int]:
    return [i * 2 for i in range(n)]


def compare_loops(n: int = 10_000) -> None:
    assert loop_append(5) == comprehension(5)
    t_loop = min(timeit.repeat(lambda: loop_append(n), number=200, repeat=5))
    t_comp = min(timeit.repeat(lambda: comprehension(n), number=200, repeat=5))
    print(f"loop+append {t_loop:.3f}s | comprehension {t_comp:.3f}s | ratio {t_loop / t_comp:.2f}x")


if __name__ == "__main__":
    show_ast()
    print("-" * 40)
    show_bytecode()
    print("-" * 40)
    dis.dis(loop_append)
    dis.dis(comprehension)
    compare_loops()
