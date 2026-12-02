import sys
from statistics import mean


class InvalidLabValueError(Exception):
    def __init__(self, line_no, message):
        super().__init__(f"line {line_no}: {message}")
        self.line_no = line_no


def parse_line(line, line_no):
    parts = [p.strip() for p in line.split(",")]
    if len(parts) != 4:
        raise InvalidLabValueError(line_no, f"expected 4 fields, got {len(parts)}")
    patient_id, test, raw_value, unit = parts
    try:
        value = float(raw_value)
    except ValueError as e:
        raise InvalidLabValueError(line_no, f"value {raw_value!r} is not a number") from e
    if value < 0:
        raise InvalidLabValueError(line_no, f"value {value} cannot be negative")
    return patient_id, test, value, unit


def read_results(path):
    good, bad = [], []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                good.append(parse_line(line, line_no))
            except InvalidLabValueError as e:
                bad.append(e)
    return good, bad


def main():
    if len(sys.argv) != 2:
        print("usage: python lab_stats.py <file>")
        return 2
    try:
        good, bad = read_results(sys.argv[1])
    except FileNotFoundError:
        print(f"error: file not found: {sys.argv[1]}")
        return 1
    except PermissionError:
        print(f"error: no permission to read: {sys.argv[1]}")
        return 1

    print(f"valid rows: {len(good)}, bad rows: {len(bad)}")
    by_test = {}
    for _, test, value, _ in good:
        by_test.setdefault(test, []).append(value)
    for test, values in sorted(by_test.items()):
        print(f"{test}: n={len(values)} min={min(values)} max={max(values)} mean={mean(values):.1f}")
    for e in bad:
        print("  skipped ->", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
