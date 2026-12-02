import copy
from typing import Any

type Record = dict[str, Any]


def add_note_buggy(note: str, notes: list[str] = []) -> list[str]:  # noqa: B006  (jaan-boojh ke bug)
    notes.append(note)
    return notes


def add_note_fixed(note: str, notes: list[str] | None = None) -> list[str]:
    notes = [] if notes is None else notes
    notes.append(note)
    return notes


def make_grid_buggy(rows: int, cols: int) -> list[list[int]]:
    return [[0] * cols] * rows


def make_grid_fixed(rows: int, cols: int) -> list[list[int]]:
    return [[0] * cols for _ in range(rows)]


def new_encounter_buggy(base: Record) -> Record:
    return base.copy()  # shallow: allergies list shared


def new_encounter_fixed(base: Record) -> Record:
    return copy.deepcopy(base)


def extend_buggy(xs: list[int]) -> list[int]:
    xs += [1]  # in-place: caller ki list badal gayi
    return xs


def extend_fixed(xs: list[int]) -> list[int]:
    return xs + [1]  # naya object


def defaults_buggy(keys: list[str]) -> dict[str, list[int]]:
    return dict.fromkeys(keys, [])  # sab keys ek hi list


def defaults_fixed(keys: list[str]) -> dict[str, list[int]]:
    return {k: [] for k in keys}


if __name__ == "__main__":
    # 1 mutable default
    add_note_buggy("pt A: headache")
    print("1 buggy:", add_note_buggy("pt B: cough"), "| fixed:", add_note_fixed("pt B: cough"))
    # 2 grid
    g = make_grid_buggy(2, 3)
    g[0][0] = 1
    h = make_grid_fixed(2, 3)
    h[0][0] = 1
    print("2 buggy:", g, "| fixed:", h)
    # 3 patient record shared (copy bug)
    base: Record = {"mrn": "SYN-001", "allergies": []}
    e1, e2 = new_encounter_buggy(base), new_encounter_buggy(base)
    e1["allergies"].append("penicillin")
    print("   (base bhi dirty ho gaya:", base["allergies"], ")")
    base = {"mrn": "SYN-001", "allergies": []}  # fresh record
    f1, f2 = new_encounter_fixed(base), new_encounter_fixed(base)
    f1["allergies"].append("penicillin")
    print("3 buggy e2:", e2["allergies"], "| fixed f2:", f2["allergies"])
    # 4 += in function
    mine = [0]
    extend_buggy(mine)
    other = [0]
    extend_fixed(other)
    print("4 buggy caller list:", mine, "| fixed caller list:", other)
    # 5 dict.fromkeys
    d = defaults_buggy(["a", "b"])
    d["a"].append(1)
    ok = defaults_fixed(["a", "b"])
    ok["a"].append(1)
    print("5 buggy:", d, "| fixed:", ok)
