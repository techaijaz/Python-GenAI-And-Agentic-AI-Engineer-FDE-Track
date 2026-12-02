# Day 07: Modules, Exceptions & File I/O

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 1, Day 7
>
> **Verified on:** Windows, Python 3.14.6, uv 0.11.29. Saare examples aur exercise solutions maine chalake dekhe hain; outputs asli hain (`0x...` jaisi cheezein aur path har machine par badalte hain).
> **Type hints:** Day 8 se pehle nahi use karte, isliye code me nahi hain.
> **Code files:** `day07/lab_stats.py` aur `day07/lab_results.txt` (hands-on, verified).

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum modules/packages aur imports (`__name__ == "__main__"`, absolute/relative, `__init__.py`), exceptions (`try/except/else/finally`, `raise`, custom exceptions, chaining), aur `with` ke saath file I/O seekhenge. (`with` ka sirf idea; poora context manager protocol Phase 4 me.)

GenAI/FDE kaam me asli code ka bada hissa yahi hai: project ko modules me todna, files/JSON/config padhna, aur LLM API ya kharab data fail hone par gracefully handle karna (invalid JSON, timeout, missing file). Healthcare me kharab lab-result lines ko crash ke bajay report karna zaroori hota hai.

---

## 2. Theory

### 2.1 Modules & packages, `__name__ == "__main__"`

**Concept:** **Module** = ek `.py` file. **Package** = modules ka folder (jisme aam taur par `__init__.py` hoti hai). `import x` se doosri file ka code use kar sakte ho.

**JS/PHP comparison:**
- JS (ESM) me `import { add } from "./mathx.js"`; PHP me `require`/`use` + autoload. Python me `import mathx` ya `from mathx import add`.
- Python me import **ek runtime statement** hai: file ka code actual me **execute** hota hai (top se neeche), wahi `export` jaisa explicit nahi; module ke saare top-level naam (functions, variables) automatically available hain.
- `__name__ == "__main__"` ka JS/PHP me seedha equivalent nahi hai (Node me `require.main === module` closest hai).

`mathx.py`:
```python
print("mathx loaded, __name__ =", __name__)
def add(a, b): return a + b
if __name__ == "__main__":
    print("run directly:", add(1, 2))
```
```
$ python mathx.py
mathx loaded, __name__ = __main__
run directly: 3
```
`use1.py`:
```python
import mathx
import mathx          # dobara import: print nahi hota, cached hai
import sys
print("mathx" in sys.modules, mathx.__name__)
print(mathx.add(2, 3))
from mathx import add as plus
print(plus is mathx.add)
```
```
mathx loaded, __name__ = mathx
True mathx
5
True
```

**Under the hood:** `import mathx` ye karta hai:
1. `sys.modules` (dict) me `"mathx"` dekho. Mil gaya to wahi object return (isiliye dobara print nahi hua).
2. Nahi mila to `sys.path` ki list me dhoondho (pehla item: **script wali directory**, phir stdlib, phir `site-packages`).
3. File mili to **ek module object banao**, `sys.modules` me daalo, aur file ka code us module ke namespace me **execute** karo.
4. Naam `mathx` ko current scope me bind karo.

Module ek object hai jiska `__dict__` uska namespace hai. Jab file direct run karte ho (`python mathx.py`), uska `__name__` `"__main__"` hota hai; import hone par `"mathx"`. Isliye `if __name__ == "__main__":` block sirf direct run par chalta hai, import par nahi. Ye "ye file script bhi hai aur library bhi" ka pattern hai.

**Common mistake / gotcha:** (1) **Apni file ka naam stdlib ya library jaisa rakhna** (`json.py`, `random.py`, `email.py`). Script folder `sys.path` me pehle aata hai, to tumhari file asli module ko **shadow** kar deti hai:
```
$ echo 'def x(): pass' > json.py
$ python -c "import json; print(json.__file__, hasattr(json, 'dumps'))"
...\json.py False
```
(2) Top-level code me heavy kaam (network call, file read) rakhna, kyunki import hote hi chal jaata hai; usse `if __name__ == "__main__":` / `main()` me rakho.

---

### 2.2 Absolute vs relative imports, `__init__.py`

**Concept:** Package = folder. `__init__.py` package import hote hi chalti hai (package ka "constructor"). **Absolute import**: `from clinic.rates import RATE`. **Relative import**: `from .rates import RATE` (`.` = isi package, `..` = parent package).

```
clinic/
    __init__.py      # from .billing import total
    billing.py       # from .rates import RATE ;  def total(n): return n * RATE
    rates.py         # RATE = 10
use2.py
```
```python
# use2.py
import clinic
print(clinic.total(3), clinic.__name__)
import clinic.rates
print(clinic.rates.__name__, clinic.billing.__package__)
```
```
clinic/__init__ runs
30 clinic
clinic.rates clinic
```
(`__init__.py` ke andar `print` tha, isliye "clinic/__init__ runs" dikha. `from .billing import total` ki wajah se `clinic.total` seedha mil gaya: ye package ka **public API** banane ka tareeqa hai.)

**JS/PHP comparison:** `__init__.py` kaafi hadd tak JS ke `index.js` (barrel file) jaisi hai jo folder import karne par chalti hai. Python 3.3+ me bina `__init__.py` ke bhi folder "namespace package" ban sakta hai, par normal packages me `__init__.py` rakho (explicit aur tools/packaging ke liye behtar).

**Under the hood:** Package bhi ek module object hai, bas uska `__path__` hota hai (folders ki list jahan submodules dhoondhne hain). `import clinic.rates` pehle `clinic` import karta hai (uska `__init__.py` chalata hai), phir `rates`. Relative import module ke `__package__` naam par chalta hai, isliye jis file ko **direct script ki tarah** chalaoge, uska parent package nahi hota:
```
$ python clinic/billing.py
ImportError: attempted relative import with no known parent package
```
Sahi tareeqa package ke andar ki file chalane ka: `python -m clinic.billing` (module ki tarah, parent package ke saath). (Humare chhote demo me `__init__.py` ki wajah se `-m` par `RuntimeWarning` bhi aaya, kyunki `__init__` pehle hi `billing` import kar chuka tha; asli project me aisa avoid karne ke liye alag `__main__.py`/entry script rakhte hain.)

**Common mistake / gotcha:** **Circular import**: `a.py` me `from b import fb` aur `b.py` me `from a import fa`:
```
$ python -c "import a"
...
ImportError: cannot import name 'fa' from ... (most likely due to a circular import)
```
(exact message Python version par thoda alag aata hai.) Karan: a import hote waqt b chalti hai, b a se `fa` maangti hai jo abhi define hi nahi hua (a abhi adhoori hai). Fix: common cheez teesre module me nikaalo, ya import function ke andar karo. Aur: **relative imports sirf package ke andar** kaam karte hain; chhote scripts me absolute imports sahi hain.

---

### 2.3 Exceptions: `try/except/else/finally`

**Concept:** Error aane par normal flow ruk jaata hai aur Python **call stack me upar** ek aisa `except` dhoondhta hai jo isse handle kare. Koi nahi mila to program crash (traceback).

**JS/PHP comparison:** JS `try/catch/finally`, PHP `try/catch/finally`. Python me naam `except`, aur extra **`else`** block hai. Python ka culture **EAFP** hai ("pehle try karo, fail ho to handle karo") vs LBYL ("pehle check karo"). Ek aur farak: JS me kuch cheezein error nahi deti (`undefined`, `NaN`); Python me `{}["k"]`, `int("x")` jaise cases **exception** hote hain.

```python
def parse(s):
    try:
        n = int(s)
    except ValueError as e:        # sirf ValueError handle
        print("bad:", e)
        return None
    else:                          # try me error NAHI aaya tabhi
        print("ok, no error")
        return n
    finally:                       # hamesha chalta hai, return ke baad bhi
        print("finally always")

print(parse("12"))
print(parse("x"))
```
```
ok, no error
finally always
12
bad: invalid literal for int() with base 10: 'x'
finally always
None
```
- `try`: risky code, **chhota** rakho.
- `except X as e`: X (aur uske subclasses) handle. Tuple se multiple: `except (KeyError, IndexError):`.
- `else`: sirf success par; isse yeh clear hota hai ki `except` sirf `try` ke risky line ke liye hai.
- `finally`: cleanup (file close, lock release) jo har haal me chalna chahiye.

**Under the hood:**
- Exceptions **objects** hain, class hierarchy me: `BaseException` → `Exception` → `ValueError`, `LookupError` → `KeyError/IndexError`, `OSError` → `FileNotFoundError/PermissionError` ... `except` upar se neeche check karta hai aur **pehla match jeetta hai** (`isinstance` jaisa, subclass bhi match). Isliye specific pehle, general baad me.
```python
print(ValueError.__mro__)
# (<class 'ValueError'>, <class 'Exception'>, <class 'BaseException'>, <class 'object'>)
try:
    [][1]
except LookupError as e:        # IndexError ka parent
    print("caught", repr(e))    # caught IndexError('list index out of range')
```
- Python 3.11+ ke zero-cost exceptions: `try` block lagane ka cost (jab error nahi aata) lagbhag zero hai; cost sirf error uthne par hai. Isliye EAFP slow nahi hai.
- `except ... as e` ke baad `e` naam block khatam hote hi **delete** ho jaata hai (reference cycle se bachne ke liye): block ke baad `print(e)` → `NameError`.
- `finally` me `return` ho to wo `try` ke return/exception ko **override** kar deta hai. Aisa mat likho.
- Python 3.11+: `ExceptionGroup` / `except*` (parallel tasks ke multiple errors) aur `e.add_note("...")` (context jodna) bhi hain; abhi sirf naam jaan lo, `asyncio` ke saath kaam aayenge.

**Common mistake / gotcha:** **Bare `except:`** ya `except Exception: pass` (errors ko nigal jaana):
```python
try:
    int("z")
except:        # SAB kuch pakad leta hai, KeyboardInterrupt (Ctrl+C) bhi; error silent
    pass
print("silent!")
```
Healthcare/billing me ye sabse khatarnak hai: data galat, par kisi ko pata nahi. **Rule:** specific exception pakdo, ya kam se kam log karo aur re-raise karo. Dusra gotcha: `try` me bahut saari lines daalna, jisse galat jagah ka error pakda jaata hai.

---

### 2.4 `raise`, custom exceptions, exception chaining

**Concept:** `raise` khud exception uthata hai. **Custom exception** apna error type hai, taaki caller ko pata chale "kya galat hua" (aur sirf wahi pakde).

```python
class InvalidLabValueError(Exception):
    def __init__(self, line_no, msg):
        super().__init__(f"line {line_no}: {msg}")
        self.line_no = line_no          # extra data attach kar sakte ho

def parse_val(s, n):
    try:
        return float(s)
    except ValueError as e:
        raise InvalidLabValueError(n, f"not a number: {s!r}") from e   # chaining

try:
    parse_val("abc", 3)
except InvalidLabValueError as e:
    print(e, "| cause:", repr(e.__cause__), "| line_no:", e.line_no)
```
```
line 3: not a number: 'abc' | cause: ValueError("could not convert string to float: 'abc'") | line_no: 3
```
- `Exception` se inherit karo (`BaseException` se nahi). Ek app-level base error banana achha pattern hai (`class AppError(Exception)`), aur uske subclasses.
- **`raise ... from e`** = **explicit chaining**: naya error uthate hue **asli karan (`__cause__`)** jod do. Traceback me dikhta hai: "The above exception was the direct cause of the following exception".
- Bina `from` ke, `except` ke andar naya `raise` karo to Python khud `__context__` set karta hai ("During handling of the above exception, another exception occurred"). `raise X from None` purana context chhupa deta hai.
- `except` ke andar khaali **`raise`** wahi exception dobara uthata hai (log karke aage bhejne ke liye).
```python
try:
    int('abc')
except ValueError as e:
    raise RuntimeError('lab parse failed') from e
```
```
Traceback (most recent call last):
  File "<string>", line 3, in <module>
    int('abc')
ValueError: invalid literal for int() with base 10: 'abc'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<string>", line 5, in <module>
    raise RuntimeError('lab parse failed') from e
RuntimeError: lab parse failed
```

**Under the hood:** Exception object par `__cause__` (explicit, `from`), `__context__` (implicit, jo handle ho raha tha), `__suppress_context__` (`from None` par `True`), aur `__traceback__` (frames ki chain) attributes hote hain. `raise` objects ko stack se upar uthata hai; har frame se unwind hote waqt `finally` blocks aur `with` cleanups chalte hain.

**Common mistake / gotcha:** Low-level error ko naye high-level error me badalte waqt **`from e` bhool jaana** ya sirf `raise MyError(str(e))` karna: asli traceback (kahan se aaya) kho jaata hai, aur debug mushkil. Aur: custom exception ke `__init__` me `super().__init__(...)` na bulana.

---

### 2.5 File I/O with `with`

**Concept:** `open(path, mode, encoding=...)` file object deta hai. `with` block ke baad file **automatically close** ho jaati hai (error aaye tab bhi).

**JS/PHP comparison:** Node me `fs.readFileSync` / `fs.promises`; PHP me `file_get_contents` / `fopen+fclose`. Python me `with open(...) as f:` standard hai, aur **file object khud iterable hai** (line by line).

```python
from pathlib import Path

with open("note.txt", "w", encoding="utf-8") as f:     # "w": likho (purana mita deta hai)
    f.write("line one\nline two\n")
    f.write("naïve café\n")
print("closed:", f.closed)                              # True

with open("note.txt", encoding="utf-8") as f:           # default mode "r"
    print(repr(f.read()))                               # poori file ek string
with open("note.txt", encoding="utf-8") as f:
    for line in f:                                      # lazy, ek line memory me
        print(repr(line.rstrip("\n")))
```
```
closed: True
'line one\nline two\nnaïve café\n'
'line one'
'line two'
'naïve café'
```
Modes: `"r"` read, `"w"` write (truncate: file khaali ho jaati hai!), `"a"` append, `"x"` sirf naya (file hai to error), `"b"` binary (`"rb"`, `"wb"`: `bytes` milte hain, `str` nahi).

```python
with open("note.txt", "a", encoding="utf-8") as f:     # append
    f.write("appended\n")
with open("b.bin", "wb") as f: f.write(bytes([0, 255, 10]))
with open("b.bin", "rb") as f: print(f.read())         # b'\x00\xff\n'
# pathlib: chhoti files ke liye short
p = Path("sub") / "x.txt"                              # / se path jodo (OS-safe)
p.parent.mkdir(exist_ok=True)
p.write_text("hi", encoding="utf-8")
print(p.read_text(encoding="utf-8"), p.suffix, p.name, p.exists())   # hi .txt x.txt True
```
File na mile to `FileNotFoundError` (`OSError` ka subclass):
```python
try:
    open("nope.txt")
except FileNotFoundError as e:
    print(type(e).__name__, e.errno, e.filename, "|", e.strerror)
# FileNotFoundError 2 nope.txt | No such file or directory
```

**Under the hood:** `open` ek layered object deta hai: **raw OS file descriptor** → **buffer** (disk par har `write` nahi jaati, buffer me jama hoti hai) → **text wrapper** (bytes ↔ `str`, encoding aur newline translate). `close()` buffer flush karta hai. Isliye `with` zaroori hai: bina close ke data disk par na pahunch sake. `with` ka matlab hai: object ka `__enter__` chale, block chale, aur **hamesha** `__exit__` chale (jahan `close()` hota hai), exception ho ya na ho. Hum ye protocol Phase 4 me khud banayenge; abhi sirf: file object me `__enter__`/`__exit__` hain.
```python
try:
    with open("note.txt", "w", encoding="utf-8") as f:
        raise RuntimeError("boom")
except RuntimeError:
    pass
print("closed:", f.closed)     # True: error ke baad bhi band hui
```

**Common mistake / gotcha:**
1. **`encoding` na dena.** Default encoding platform/locale par depend karti hai (Windows par aksar UTF-8 nahi). Isse "mere laptop par chalta hai" bug aate hain (naye Python versions me default UTF-8 hone wala hai, par abhi `encoding="utf-8"` hamesha explicitly do). Galat encoding par `UnicodeDecodeError`:
```python
Path("latin.txt").write_bytes("café".encode("latin-1"))
try:
    open("latin.txt", encoding="utf-8").read()
except UnicodeDecodeError as e:
    print(type(e).__name__)           # UnicodeDecodeError
print(open("latin.txt", encoding="utf-8", errors="replace").read())   # caf�
```
2. **`"w"` se purani file uda dena.** Append ke liye `"a"`.
3. **`open()` bina `with`** ke karna aur `close()` bhool jaana. (`f = open(...)` ke baad `f.closed` `False` rehta hai jab tak band na karo.)
4. **Badi file par `f.read()`** (poori memory me); line by line loop use karo.
5. Relative path **current working directory (CWD)** se resolve hota hai, script ke folder se nahi. Script ke saath wali file ke liye `Path(__file__).resolve().parent / "data.txt"` use karo.

---

## 3. Hands-on: Lab-results file stats CLI

Roadmap task: **CLI jo text file padhe, errors handle kare, stats print kare.** Example hook: kharab lines par custom `InvalidLabValueError`.

**Pehle khud try karo.** `day07/lab_results.txt` banao (synthetic data):
```
# synthetic lab results: patient_id,test,value,unit
P001,glucose,95,mg/dL
P002,glucose,110.5,mg/dL
P003,hemoglobin,13.2,g/dL
P004,glucose,abc,mg/dL
P005,hemoglobin,-4,g/dL
P006,glucose

P007,hemoglobin,14.1,g/dL
P008,glucose,102,mg/dL
```
`day07/lab_stats.py` me:
1. `InvalidLabValueError` (line number ke saath) banao.
2. `parse_line(line, line_no)`: 4 fields na hon, value number na ho, ya negative ho to `InvalidLabValueError` uthao (number na hone par `from e` se chain karo).
3. `read_results(path)`: file `with` + `encoding="utf-8"` se line by line padho; khaali lines aur `#` comments chhodo; kharab lines **crash kiye bina** alag list me jama karo.
4. `main()`: `sys.argv[1]` se file lo; file na mile (`FileNotFoundError`) to saaf message aur non-zero exit code; valid/bad count, har test ka `n/min/max/mean`, aur skipped lines print karo.
5. `if __name__ == "__main__":` se chalao.

<details>
<summary>Solution (`day07/lab_stats.py`, verified)</summary>

```python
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
```

Output (`uv run day07/lab_stats.py day07/lab_results.txt`, exit code 0):
```
valid rows: 5, bad rows: 3
glucose: n=3 min=95.0 max=110.5 mean=102.5
hemoglobin: n=2 min=13.2 max=14.1 mean=13.6
  skipped -> line 5: value 'abc' is not a number
  skipped -> line 6: value -4.0 cannot be negative
  skipped -> line 7: expected 4 fields, got 2
```
Galat file par: `error: file not found: nope.txt` (exit code 1); bina argument ke: `usage: ...` (exit code 2).

**Dhyan dene wali baatein:**
- `read_results` file errors (`FileNotFoundError`) **upar jaane deta hai** (jo is level par handle nahi ho sakta), aur `main` (jo user se baat karta hai) unhe pakadta hai. Har layer wahi handle kare jo wo samajh sake.
- `InvalidLabValueError` sirf **expected, per-line** problems ke liye hai, aur loop me pakda jaata hai taaki ek kharab line poora kaam na roke. Koi unexpected bug (jaise typo) alag tarah se crash karega, jo sahi hai.
- `main()` return code deta hai, `sys.exit(main())` use karta hai: shell/CI "success/failure" jaan sake.
- `float("nan")` aur `float("inf")` bhi `float()` parse kar leta hai (`nan < 0` `False` hota hai); asli lab pipeline me inhe alag se reject karna padega. Synthetic demo me skip kiya.
- Data me real patient info mat daalna; ye sirf synthetic hai.
</details>

### Extra Practice 1 (Easy)
`safe_int(s, default=None)` likho jo `int(s)` return kare, aur `ValueError`/`TypeError` par `default`. Test: `"42"`, `"x"`, `None`, `"3.5"`.

<details>
<summary>Solution</summary>

```python
def safe_int(s, default=None):
    try:
        return int(s)
    except (ValueError, TypeError):
        return default

print(safe_int("42"), safe_int("x"), safe_int(None, -1), safe_int("3.5"))
# 42 None -1 None
```
`int(None)` `TypeError` deta hai, `int("x")` `ValueError`, isliye dono tuple me. `int("3.5")` bhi `ValueError` hai (decimal string ko seedha int nahi karta).
</details>

### Extra Practice 2 (Medium)
`load_config(path)` likho jo JSON config file padhe. File na mile ya JSON kharab ho to dono ko ek custom `ConfigError` me badlo (**`from e` ke saath**). Teen files par test karo: sahi, kharab JSON, missing.

<details>
<summary>Solution</summary>

```python
import json
from pathlib import Path


class ConfigError(Exception):
    pass


def load_config(path):
    try:
        text = Path(path).read_text(encoding="utf-8")
        return json.loads(text)
    except FileNotFoundError as e:
        raise ConfigError(f"config missing: {path}") from e
    except json.JSONDecodeError as e:
        raise ConfigError(f"config not valid JSON: {path}") from e


Path("good.json").write_text('{"model": "mock"}', encoding="utf-8")
Path("bad.json").write_text('{"model": ', encoding="utf-8")
for p in ["good.json", "bad.json", "none.json"]:
    try:
        print(load_config(p))
    except ConfigError as e:
        print("ConfigError:", e, "| cause:", type(e.__cause__).__name__)
```
```
{'model': 'mock'}
ConfigError: config not valid JSON: bad.json | cause: JSONDecodeError
ConfigError: config missing: none.json | cause: FileNotFoundError
```
Caller ko sirf `ConfigError` pakadna hai; neeche ka asli karan `__cause__` me safe hai.
</details>

---

## 4. AI Connection

**LLM ka JSON output kharab aata hai.** Models kabhi-kabhi `Sure! Here is the JSON: {...` jaisa text bhej dete hain. Wahi pattern: low-level error pakdo, apne domain error me badlo, `from e` se chain karo, aur caller (retry/fallback) decide kare:
```python
import json

class LLMResponseError(Exception):
    pass

def parse_llm_json(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise LLMResponseError(f"model returned invalid JSON: {text[:30]!r}") from e

print(parse_llm_json('{"icd10": "E11.9"}'))                 # {'icd10': 'E11.9'}
try:
    parse_llm_json('Sure! Here is the JSON: {"icd10"')
except LLMResponseError as e:
    print(e)           # model returned invalid JSON: 'Sure! Here is the JSON: {"icd1'
```
Is `LLMResponseError` par kal ka `@retry` (Day 6) lagaya ja sakta hai ("bad JSON aaye to model ko dobara bhejo"). Aur modules/packages: real agent project `agents/`, `tools/`, `prompts/` packages me bantta hai; prompts/config files `Path(__file__).parent / "prompts" / "x.txt"` se padhi jaati hain. (Ye mock hai; asli SDK Phase 8 me.)

---

## 5. Interview Questions

**Q1. `if __name__ == "__main__":` kya karta hai aur kyun use karte hain? Import kaise kaam karta hai?**

<details>
<summary>Answer</summary>

File direct chalane par uska `__name__` `"__main__"` hota hai, import hone par module ka naam. Isliye is block ka code sirf direct run par chalta hai, import par nahi, jisse file script aur reusable module dono ban jaati hai. Import: pehle `sys.modules` cache dekho, nahi mila to `sys.path` me file dhoondho, module object banao, `sys.modules` me daalo, aur file ka code execute karo; isliye module ka top-level code import par sirf ek baar chalta hai.
</details>

**Q2. `try/except/else/finally` me `else` aur `finally` kab chalte hain? Bare `except:` kyun bura hai?**

<details>
<summary>Answer</summary>

`else` sirf tab chalta hai jab `try` me koi exception nahi aayi; `finally` hamesha chalta hai (error, return, ya normal), cleanup ke liye. Bare `except:` (aur `except Exception: pass`) sab kuch pakad leta hai, `KeyboardInterrupt`/`SystemExit` bhi (bare wala), aur bugs ko silent kar deta hai. Specific exception pakdo, ya log karke re-raise karo.
</details>

**Q3. `raise ... from e` kya karta hai? `__cause__` aur `__context__` me kya farak hai?**

<details>
<summary>Answer</summary>

`raise NewError(...) from e` explicit chaining hai: `e` ko new exception ke `__cause__` me rakhta hai, aur traceback me "direct cause of" dikhta hai, jisse asli karan debug me bacha rehta hai. `__context__` Python khud set karta hai jab `except` block ke andar naya exception uthta hai (bina `from` ke); traceback me "During handling of the above exception, another exception occurred" aata hai. `from None` context chhupa deta hai.
</details>

---

**Agla step:** `day07/` ka code `python-ai-journey` me commit karo (Phase 1 project #2: File stats CLI). Jab ready ho to bolo **"Day 8 start karo"**.
