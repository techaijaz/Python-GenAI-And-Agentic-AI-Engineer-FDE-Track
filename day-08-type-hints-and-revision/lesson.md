# Day 08: Type Hints + Phase 1 Revision

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 1, Day 8
>
> **Verified on:** Windows, Python 3.14.6, uv 0.11.29, mypy 2.4.1 (`uvx mypy --strict`). Saare examples chalaye hain; mypy ke error messages asli output hain. Mypy ke messages version ke saath thode badal sakte hain.
> **Type hints:** Aaj se har code me type hints hain (roadmap ka rule).
> **Code files:** `day08/` (Day 5, 6, 7 ka code type-annotate kiya + `messages.py`); `uvx mypy --strict day08/` → `Success: no issues found in 4 source files`.

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum type hints seekhenge: `list[int]`, `dict[str, Any]`, `X | None`, `Literal`, `TypedDict`, `Callable`, aur generics ke basics. Phir pichla Phase 1 ka saara code annotate karke `mypy --strict` pass karayenge, aur Phase 1 ka revision karenge.

**Kyun:** Pydantic, FastAPI aur LLM structured output (tool schemas) sab type hints ko **runtime par padhte hain** (is liye ye sirf "documentation" nahi hain). Aur agent code me `Message`, `Callable` tool signatures jaise types bugs jaldi pakadte hain.

---

## 2. Theory

### 2.1 Type hints kya hain (aur kya NAHI)

**Concept:** `x: int`, `def f(a: str) -> bool` jaisi annotations code me type ka **hint** deti hain. Python inhe **enforce nahi karta**. Inhe padhne wale hain: type checker (`mypy`, `pyright`), IDE, aur frameworks (Pydantic, FastAPI).

**JS/PHP comparison:** TypeScript jaisa hi idea, par farak ye hai: TS ek compiler step hai jo errors rokta hai aur types hata deta hai; Python me hints **runtime par bhi maujood rehte hain** (`__annotations__`) par interpreter unhe check nahi karta. PHP me type declarations (`int $a`) **runtime par enforce** hote hain (Python ke hints nahi).

```python
def add(a: int, b: int) -> int:
    return a + b

print(add("x", "y"))        # runtime par chal jaata hai! "xy"
print(add.__annotations__)
```
```
xy
{'a': <class 'int'>, 'b': <class 'int'>, 'return': <class 'int'>}
```
Lekin `uvx mypy --strict a.py` ye error deta hai:
```
a.py:7: error: Argument 1 to "add" has incompatible type "str"; expected "int"  [arg-type]
```
Dono tarah ki checking alag cheez hain: **static** (mypy, code chalaye bina) aur **runtime** (Python khud, jo yahan kuch nahi karta).

**Under the hood:** Annotations function ke `__annotations__` dict me store hoti hain, aur variable annotations module/class ke `__annotations__` me. Python 3.14 se annotations **lazily** evaluate hoti hain (PEP 649): jab tak koi unhe padhe nahi, evaluate nahi hotin. Isliye forward reference (abhi define ho rahi class ka naam) quotes ke bina chalta hai:
```python
class Node:
    def link(self, other: Node) -> Node:      # Node abhi ban raha hai, phir bhi theek
        return other
print(Node.link.__annotations__)
# {'other': <class '__main__.Node'>, 'return': <class '__main__.Node'>}
```
(3.14 se pehle yahan `"Node"` quotes ya `from __future__ import annotations` lagana padta tha. Purane Python version par chalane ho to ye yaad rakho.) Runtime par hints padhne ke liye `typing.get_type_hints(fn)` ya `annotationlib.get_annotations` use hote hain; yahi Pydantic/FastAPI karte hain.

**Common mistake / gotcha:** Ye sochna ki hints se code "safe" ho gaya. `s: int = "oops"` runtime par kuch nahi bolta. Sirf checker chalane par (ya CI me) hi fayda hai, isliye `mypy --strict` apni workflow me rakho (Day 2 ka tooling).

---

### 2.2 Basic types: `list[int]`, `dict[str, Any]`, `X | None`, `Any`

**Concept:**
```python
x: list[int] = [1, 2]               # int ki list
d: dict[str, int] = {"a": 1}        # keys str, values int
t: tuple[str, int] = ("a", 1)       # fixed length: har position ka alag type
t2: tuple[int, ...] = (1, 2, 3)     # variable length, sab int
s: set[str] = {"a"}
name: str | None = None             # str ya None  (Optional[str] ka naya naam)
```
- Python 3.9+ me built-in `list`, `dict` seedha generics hain; purane `typing.List`, `typing.Dict` ki zaroorat nahi.
- `X | Y` (3.10+) = union. `X | None` sabse zyada kaam aata hai: wahi Day 5 ka `notes=None` pattern.
- `Any` = "kuch bhi, checker mat dekho" (escape hatch).

Mypy ab galtiyan pakadta hai:
```python
x: list[int] = [1, 2]
x.append("s")           # error: Argument 1 to "append" of "list" has incompatible type "str"; expected "int"
d: dict[str, int] = {"a": 1}
d["b"] = "no"           # error: Incompatible types in assignment (expression has type "str", target has type "int")
```

**Narrowing (`X | None`):** `None` ho sakta hai to pehle check karna padta hai:
```python
def first_word(text: str | None) -> str:
    return text.split()[0]        # error: Item "None" of "str | None" has no attribute "split"

def first_word_ok(text: str | None) -> str:
    if text is None:              # is check ke baad checker jaanta hai ki yahan text str hai
        return ""
    return text.split()[0]
```
Isi ko **narrowing** kehte hain: `if x is None`, `isinstance`, truthiness; checker branch ke andar type chhota kar deta hai. Ye JS ke `null` bugs (`Cannot read properties of null`) ko code chalane se pehle pakadta hai.

**Under the hood:** `list[int]` runtime par ek `types.GenericAlias` object hai (`typing.get_origin(list[int])` → `list`, `typing.get_args(dict[str, int])` → `(str, int)`). `int | None` runtime par ek union object hai. Ye sab sirf **metadata** hai; asli list ko `int` ka pata nahi, isliye `[1, "a"]` ko runtime par rok nahi sakta.

**Common mistake / gotcha:** `Any` ka bahut use. `Any` **infectious** hai: checker chup ho jaata hai aur galat code nikal jaata hai:
```python
x: Any = "s"
y: int = x          # mypy chup. Runtime par y ab bhi "s" hai.
```
`Any` sirf tab jab sach me type nahi pata (jaise `json.loads` ka result); jahan jaanta ho wahan `object` ya sahi type do. `--strict` me `Returning Any from function declared to return "int"` jaise errors isi liye aate hain.

---

### 2.3 `Literal` aur `TypedDict`

**Concept:** `Literal["a", "b"]` = sirf ye exact values. `TypedDict` = **dict jiski keys fixed aur types known** hain (JSON-jaisa shape).

```python
from typing import Literal, NotRequired, TypedDict

class Message(TypedDict):
    role: Literal["user", "assistant", "system"]
    content: str
    name: NotRequired[str]        # optional key

m: Message = {"role": "user", "content": "hi"}                     # theek
bad: Message = {"role": "bot", "content": "hi"}
missing: Message = {"role": "user"}
print(type(m), m)
```
```
<class 'dict'> {'role': 'user', 'content': 'hi'}
```
mypy:
```
error: Incompatible types (expression has type "Literal['bot']", TypedDict item "role" has type "Literal['user', 'assistant', 'system']")  [typeddict-item]
error: Missing key "content" for TypedDict "Message"  [typeddict-item]
```
Ye wahi chat `messages` list ka shape hai jo Day 4 me dekha tha: LLM APIs `{"role": ..., "content": ...}` hi lete hain.

**JS/PHP comparison:** TS ke `interface Message { role: "user" | "assistant"; content: string }` ke barabar. TypeScript ke `"user" | "assistant"` string-literal unions ko Python me `Literal[...]` kehte hain.

**Under the hood:** `TypedDict` runtime par bhi **sadi `dict`** hai (output me `<class 'dict'>`). Koi validation nahi hoti, koi class instance nahi banta. Isliye bahar se aaya data (`json.loads`) type check se nahi guzarta:
```python
import json
r: Row = json.loads('{"id": "not-int"}')   # mypy chup (json.loads Any deta hai)
print(r)                                    # {'id': 'not-int'}
```
Runtime validation chahiye to **Pydantic** (Phase 5+) use karte hain. Hint = "tum kya maante ho", validation = "data sach me waisa hai ya nahi".

**Common mistake / gotcha:** TypedDict ko "validated model" samajhna (upar wala example), ya `Literal` me galti se `str` likhna (`role: str` koi bhi string allow karta hai, typo `"asistant"` bhi).

---

### 2.4 `Callable`

**Concept:** Function ka type: `Callable[[arg types], return type]`. Day 5 ka "functions are objects" aur tools dict yahan type hota hai.

```python
from collections.abc import Callable
from typing import Any

type ToolFn = Callable[[dict[str, Any]], str]    # type alias (3.12+ syntax)

def lookup_patient(args: dict[str, Any]) -> str:
    return f"synthetic patient #{args['id']}"

TOOLS: dict[str, ToolFn] = {"lookup_patient": lookup_patient}
TOOLS["bad"] = lambda x: 5         # error: ... "Callable[[dict[str, Any]], int]", target ... "Callable[[dict[str, Any]], str]"

def run_tool(name: str, args: dict[str, Any]) -> str | None:
    tool = TOOLS.get(name)         # type: ToolFn | None  (dict.get None de sakta hai!)
    if tool is None:
        return None
    return tool(args)
```
`Callable[..., R]` = "koi bhi arguments, return R" (jab signature ki parwah nahi).

**JS/PHP comparison:** TS: `(args: Record<string, any>) => string`. PHP me `callable` type hai par signature nahi bata sakta.

**Under the hood:** `Callable` ab `collections.abc` me hai (purana `typing.Callable` deprecated alias hai). Runtime par ye sirf metadata hai; call hone par koi argument check nahi.

**Common mistake / gotcha:** `dict.get()` ka result `X | None` hota hai aur use bina check ke call karna (`TOOLS.get(name)(args)`) mypy me error deta hai, aur runtime par `TypeError: 'NoneType' object is not callable`. Upar `if tool is None` wala narrowing use karo.

---

### 2.5 Generics basics (`TypeVar`, `ParamSpec`)

**Concept:** Generic function: ek hi function alag types ke saath kaam kare, par **input aur output ka relation yaad rakhe**.

```python
def first[T](items: list[T]) -> T | None:        # Python 3.12+ syntax
    return items[0] if items else None

print(first([3, 4]), first(["a"]), first([]))    # 3 a None
# mypy: first([1, 2]) -> "int | None",  first(["a"]) -> "str | None"
```
`T` ek placeholder hai: `list[int]` do to `int | None` milega, `list[str]` do to `str | None`. (`Any` se ye relation gum ho jaata hai.) Purani syntax: `T = TypeVar("T")` alag se; nayi `def first[T](...)` 3.12+ me seedha.

Dusra example: `group_by` jo key function ke type se result ka type nikaalta hai:
```python
from collections.abc import Callable

def group_by[T, K](items: list[T], key: Callable[[T], K]) -> dict[K, list[T]]:
    out: dict[K, list[T]] = {}
    for it in items:
        out.setdefault(key(it), []).append(it)
    return out

print(group_by(["apple", "avocado", "bean"], lambda s: s[0]))   # {'a': ['apple', 'avocado'], 'b': ['bean']}
print(group_by([1, 2, 3, 4], lambda n: n % 2 == 0))             # {False: [1, 3], True: [2, 4]}
```

**Decorators ka type (Day 6 ka kaam yahan khatam hota hai):** decorator ko is tarah type karte hain ki **decorated function ki asli signature bachi rahe**. Iske liye **`ParamSpec`** (`**P`) chahiye: "ye function ke saare parameters (naam aur type) jo bhi hon":
```python
import functools
from collections.abc import Callable

def log_calls[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"[log] {func.__name__} args={args} kwargs={kwargs}")
        return func(*args, **kwargs)
    return wrapper
```
`R` return type hai, `P` parameters. Bina iske:
```python
def weak[R](func: Callable[..., R]) -> Callable[..., R]:    # signature "kuch bhi"
    return func

@weak
def g(x: int) -> int:
    return x

g("wrong")        # mypy chup! signature kho gaya
```
Aur bilkul untyped decorator par `--strict` kehta hai: `Untyped decorator makes function "f" untyped  [untyped-decorator]`. Hamare typed `@timer @log_calls def add(a: int, b: int)` ke baad mypy `add` ko `def (a: int, b: int) -> int` hi dikhata hai (maine `reveal_type(add)` se dekha).

**JS/PHP comparison:** TS generics `function first<T>(items: T[]): T | undefined`. `ParamSpec` TS ke `Parameters<F>` utility type jaisa kaam karta hai.

**Under the hood:** Generics runtime par kuch nahi karte (type erasure jaisa); `first` ke andar `T` ka koi runtime object kaam nahi aata. Ye sirf checker ke liye bookkeeping hai.

**Common mistake / gotcha:** Decorator ko `Callable[..., Any]` se type kar dena (signature gum, checker bekaar), aur `retry` jaise wrapper me `for` loop ke baad `raise AssertionError(...)` na likhna: mypy ko lagta hai loop khatam hone par function `None` return karega ("Missing return statement"), isliye explicit unreachable path likhna padta hai (toolkit me dekho).

---

### 2.6 `mypy --strict` workflow aur chhote tips

- Install/run: `uv add --dev mypy` phir `uv run mypy --strict .` (ya bina install ke `uvx mypy --strict .`).
- Naye code me pehle `-> None`/return type likhna sikho; `--strict` har function ko annotate karwata hai.
- Jab checker galat ho ya third-party library untyped ho: `# type: ignore[error-code]`, **code ke saath** likho, warna bahut kuch chhup jaata hai. Strict mode unused ignores ko bhi pakadta hai.
- `typing.cast(str, v)` sirf checker ko batata hai; runtime par kuch nahi badalta (galat cast ka zimma tumhara).
- `Optional[X]` purana naam hai `X | None` ka; naye code me `X | None`.
- Hint kitna bhi sahi ho, **bahar se aane wala data** (API/JSON/LLM output) ko validate karna alag kaam hai (Pydantic).
- mypy ki jagah/ke saath pyright jaise doosre checkers bhi hain; tools tezi se badalte hain, isliye official docs dekhna (may be out of date).

---

## 3. Hands-on: Pichle saare code ko annotate karo, `mypy --strict` pass karao

**Pehle khud try karo.** `day08/` me (code Day 5, 6, 7 se copy karo) in files me type hints lagao:
1. `calculator.py` (Day 5): `calculate(expr: str) -> float | str`; `add_note(note, notes=None)` ka type.
2. `toolkit.py` (Day 6): `timer`, `log_calls`, `retry`, `audit_log` ko `ParamSpec` se type karo; `FakeLLM` class.
3. `lab_stats.py` (Day 7): `Row` type alias, `parse_line`, `read_results`, `main(argv: list[str]) -> int`.
4. Naya `messages.py`: `Message` (`TypedDict`, `Literal` role), `ToolFn` (`Callable`), `run_tool`, `last_user_message`, generic `first`.
5. `uvx mypy --strict day08/` chalao jab tak `Success` na aaye. Jo error aaye use samjho, `Any` ya `# type: ignore` se mat chhupao.

<details>
<summary>Solution: `day08/calculator.py`, `lab_stats.py`, `messages.py`</summary>

Poora code `day08/` me hai. Mukhya types:

```python
# calculator.py
def calculate(expr: str) -> float | str: ...
def add_note(note: str, notes: list[str] | None = None) -> list[str]: ...

# lab_stats.py
type Row = tuple[str, str, float, str]          # (patient_id, test, value, unit)
class InvalidLabValueError(Exception):
    def __init__(self, line_no: int, message: str) -> None: ...
def parse_line(line: str, line_no: int) -> Row: ...
def read_results(path: str) -> tuple[list[Row], list[InvalidLabValueError]]: ...
def main(argv: list[str]) -> int: ...           # sys.exit(main(sys.argv))

# messages.py
class Message(TypedDict):
    role: Literal["user", "assistant", "system"]
    content: str
    name: NotRequired[str]
type ToolFn = Callable[[dict[str, Any]], str]
def run_tool(name: str, args: dict[str, Any]) -> str | None: ...
def last_user_message(history: list[Message]) -> Message | None: ...
```

**`mypy --strict` ne jo cheezein pakdin (aur unke fix):** (`main(argv)` wala change mypy ka error nahi, mera design choice tha.)
1. `calculator.py`: `return float(a) ** 0.5` par `Returning Any from function declared to return "float | str"`. Typeshed me `float ** float` ka return `Any` hai. Fix: `root: float = float(a) ** 0.5; return root`.
2. `toolkit.py`: `retry` ke `for` loop ke baad `raise AssertionError("unreachable: times >= 1 chahiye")`, warna missing return.
3. `lab_stats.py`: `main()` ko `main(argv)` banaya taaki test karna aasan ho (global `sys.argv` par nirbhar nahi), aur `by_test: dict[str, list[float]]` explicitly annotate kiya (khaali `{}` par `setdefault` karne par mypy ko type nahi milta: `Need type annotation for ...`).

Verification:
```
$ uvx mypy --strict day08/
Success: no issues found in 4 source files
```
Aur chalane par outputs Day 5/6/7 jaise hi hain (`python day08/lab_stats.py day08/lab_results.txt` → `valid rows: 5, bad rows: 3`, `messages.py` → `3 a None` wagairah).
</details>

### Extra Practice 1 (Easy)
`word_freq(text: str)` likho jo words ki frequency `dict[str, int]` me de (type hints ke saath). Phir `mean_or_none(nums: list[float]) -> float | None` likho aur `mean_or_none([1.0, 2.0]) + 1` par mypy ka error dekho.

<details>
<summary>Solution</summary>

```python
def word_freq(text: str) -> dict[str, int]:
    freq: dict[str, int] = {}
    for w in text.lower().split():
        freq[w] = freq.get(w, 0) + 1
    return freq

def mean_or_none(nums: list[float]) -> float | None:
    return sum(nums) / len(nums) if nums else None

m = mean_or_none([1.0, 2.0])
print(m + 1)
```
```
error: Unsupported operand types for + ("None" and "int")  [operator]
note: Left operand is of type "float | None"
```
Fix: pehle `if m is not None:`. `X | None` return karne ka matlab hi ye hai ki caller ko check karwaya jaye.
</details>

### Extra Practice 2 (Medium)
Upar ka `group_by[T, K]` apne aap likho aur dono tests (`str` ki pehli letter se, `int` ke even/odd se) chalao. Phir `mypy --strict` se pass karao.

<details>
<summary>Solution</summary>

Upar section 2.5 me poora code aur output hai (`{'a': ['apple', 'avocado'], 'b': ['bean']}` aur `{False: [1, 3], True: [2, 4]}`), aur `mypy --strict` us par pass hua. Dhyan do: `out: dict[K, list[T]] = {}` annotation zaroori hai, warna mypy ko khaali dict ka type samajh nahi aata ("Need type annotation").
</details>

---

## 4. AI Connection

**Frameworks hints ko runtime par padhte hain.** Tool-calling ya FastAPI jaisi libraries function ki type hints + docstring se LLM ko tool schema banake deti hain. Uska chhota roop:
```python
import typing
from typing import Literal

def lookup_patient(patient_id: int, include_notes: bool = False,
                   fmt: Literal["json", "text"] = "json") -> str:
    "Synthetic patient lookup"
    return "ok"

print(typing.get_type_hints(lookup_patient))
# {'patient_id': <class 'int'>, 'include_notes': <class 'bool'>,
#  'fmt': typing.Literal['json', 'text'], 'return': <class 'str'>}
```
Isi dict se "patient_id integer hai, fmt sirf `json`/`text`" jaisa JSON schema ban sakta hai. FastAPI path/body parameters isi tareeqe se validate karta hai, Pydantic models fields ke types se. (Pydantic/FastAPI is code me install nahi kiye, isliye unka behaviour yahan "not verified"; Phase 5+ me aayenge.) Isiliye Day 6 ka `functools.wraps` / `ParamSpec` (signature preserve karna) aur Day 8 ke hints saath me zaroori hain: decorator ke baad bhi signature sahi dikhni chahiye.

Aur `Message` TypedDict + `Literal` role wahi shape hai jo chat APIs lete hain; `ToolFn = Callable[[dict[str, Any]], str]` wahi tool-registry hai jo Day 6 me `@tool` se bhari thi.

---

## 5. Phase 1 Revision (Day 1 to 8)

| Day | Topic | Ek line me yaad rakho |
|---|---|---|
| 1 | Setup & `uv` | Project/venv/dependencies `uv` se; `uv run` sahi interpreter chalata hai |
| 2 | Dev tooling | `ruff` (lint/format), `mypy`, `pytest` workflow |
| 3 | Types & strings | Dynamic par **strong** typing (`"1" + 1` error); truthiness; f-strings |
| 4 | Collections | list/tuple/dict/set, comprehensions, `enumerate/zip/sorted(key=)` |
| 5 | Control flow & functions | `match`, `for...else`, defaults **ek baar** evaluate hote hain (mutable default trap), `*args/**kwargs` |
| 6 | Closures & decorators | Closure = function + cells; `@x` = `f = x(f)`; `wraps` |
| 7 | Modules, exceptions, files | Import = `sys.modules` + execute; `raise ... from`; `with open(..., encoding=...)` |
| 8 | Type hints | Hints runtime par enforce nahi hote; mypy + frameworks inhe padhte hain |

**Phase 1 evaluation (Phase 2 se pehle khud jawab do, phir dekho):**

<details>
<summary>1. `"1" + 1` Python me error kyun deta hai aur JS me kyun nahi?</summary>

Python **strongly typed** hai: `str` aur `int` ko chup-chaap convert nahi karta, `TypeError` deta hai. JS **weakly typed** coercion karta hai (`"1" + 1` → `"11"`). Python dynamically typed hai (type value ke saath jaata hai, variable ke saath nahi) par strong hai.
</details>

<details>
<summary>2. `def f(x, items=[])` me bug kya hai aur kaise fix karte ho?</summary>

Default value def ke waqt **ek baar** evaluate hoti hai aur `__defaults__` me rehti hai, isliye har call wahi list share karti hai. Fix: `items=None`, phir andar `if items is None: items = []`. Typed version: `items: list[str] | None = None`.
</details>

<details>
<summary>3. `@decorator` ka bina `@` wala equivalent kya hai? `functools.wraps` kyun?</summary>

`f = decorator(f)`. `wraps` original ka `__name__`, `__doc__`, signature (`__wrapped__`) wrapper par copy karta hai, taaki debugging, introspection aur frameworks sahi chalen.
</details>

<details>
<summary>4. Closure kya hai, `nonlocal` kab chahiye, aur loop me lambdas ka late-binding bug kya hai?</summary>

Closure = inner function + enclosing variables ke cells (`__closure__`). `nonlocal` tab chahiye jab inner function enclosing variable ko **rebind** kare. Late binding: closure variable pakadta hai, value nahi, aur loop ki saari lambdas ek hi cell share karti hain, isliye `[lambda: i for i in range(3)]` sab `2` dete hain. Fix: `lambda i=i: i`, factory function, ya `functools.partial`.
</details>

<details>
<summary>5. `X | None` aur `Literal["user", "assistant"]` kab use karte ho?</summary>

`X | None` jab value ho bhi sakti hai ya nahi (optional parameter, `dict.get`, search result), aur caller ko `None` check karna padta hai (narrowing). `Literal[...]` jab value sirf kuch fixed strings/numbers me se ho (chat `role`, `fmt`, mode), taaki typo checker pakad le. Dono runtime par enforce nahi hote, sirf mypy/frameworks.
</details>

<details>
<summary>6. 3 baar retry karne wala decorator likho. Ek custom exception banao aur `raise ... from` se chain karo.</summary>

`day08/toolkit.py` ka `retry(times=3)` (aakhri attempt par `raise` se error upar), aur `day08/lab_stats.py` ka `InvalidLabValueError` (`raise InvalidLabValueError(...) from e`). Dono `mypy --strict` pass hain.
```python
# core idea
def retry[**P, R](times: int = 3, delay: float = 0) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == times:
                        raise
                    time.sleep(delay)
            raise AssertionError("unreachable")
        return wrapper
    return decorator
```
</details>

---

## 6. Interview Questions

**Q1. Python type hints runtime par enforce hote hain? Phir kis kaam aate hain?**

<details>
<summary>Answer</summary>

Nahi. Python unhe `__annotations__` me rakhta hai par check nahi karta (`add("x", "y")` chal jaata hai). Kaam aate hain: static checkers (mypy/pyright) jo code chalaye bina galtiyan pakadte hain, IDE autocomplete, aur frameworks (Pydantic, FastAPI) jo unhe runtime par padhkar validation/schema banate hain.
</details>

**Q2. `Optional[str]`, `str | None` aur narrowing kya hai? `Any` aur `object` me farak?**

<details>
<summary>Answer</summary>

`Optional[str]` aur `str | None` ek hi hain (value `None` ho sakti hai). Narrowing: `if x is None: return` ke baad checker x ko `str` samajhta hai. `Any` type checking band kar deta hai (kuch bhi assign/call ho sakta hai, "infectious"), jabki `object` sab ka base type hai par us par sirf object ke operations allowed hain, isliye `isinstance` se narrow karna padta hai.
</details>

**Q3. `TypedDict` aur `dataclass`/Pydantic model me kya farak hai?**

<details>
<summary>Answer</summary>

`TypedDict` runtime par sadi `dict` hai, sirf checker ke liye shape batata hai; koi validation ya methods nahi. `dataclass` ek asli class banata hai (attribute access, `__init__`, `__repr__`), par wo bhi types enforce nahi karta. Pydantic model fields ke types par runtime validation/conversion karta hai. External data (JSON, LLM output) ke liye Pydantic.
</details>

---

**Phase 1 khatam.** Agla step: `day08/` ka code `python-ai-journey` me commit karo. Phase 2 (Python Internals) shuru karne se pehle upar ke 6 evaluation questions bina dekhe jawab do. Jab ready ho to bolo **"Day 9 start karo"**.
