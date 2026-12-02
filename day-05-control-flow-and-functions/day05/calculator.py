# day05/calculator.py
def calculate(expr):
    match expr.split():
        case [a, ("+" | "-" | "*" | "/") as op, b]:
            try:
                x, y = float(a), float(b)
            except ValueError:
                return f"error: '{a}' ya '{b}' number nahi hai"
            match op:
                case "+":
                    return x + y
                case "-":
                    return x - y
                case "*":
                    return x * y
                case "/":
                    return "error: zero se divide nahi" if y == 0 else x / y
        case ["sqrt", a]:
            return float(a) ** 0.5
        case ["sum", *nums]:
            return sum(float(n) for n in nums)
        case []:
            return "error: khali input"
        case _:
            return f"error: samajh nahi aaya: {expr!r}"


# --- Mutable default bug (patient notes leak) ---
def add_note_buggy(note, notes=[]):
    notes.append(note)
    return notes


def add_note(note, notes=None):
    if notes is None:
        notes = []
    notes.append(note)
    return notes


if __name__ == "__main__":
    for e in ["2 + 3", "10 / 4", "7 / 0", "sqrt 16", "sum 1 2 3.5", "abc * 2", "", "2 ^ 3"]:
        print(f"{e!r:15} -> {calculate(e)}")
    print("--- bug ---")
    print(add_note_buggy("pt A: headache"))
    print(add_note_buggy("pt B: cough"))
    print("--- fix ---")
    print(add_note("pt A: headache"))
    print(add_note("pt B: cough"))
