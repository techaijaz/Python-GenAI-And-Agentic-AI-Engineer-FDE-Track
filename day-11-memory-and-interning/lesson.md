# Day 11: Memory & Interning

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 2, Day 11
>
> **Verified on:** Windows, CPython 3.14.6 (normal, GIL wala build), uv 0.11.29, mypy 2.4.1. Saare examples chalaye hain; outputs asli hain.
> **Zaroori note:** Object sizes, `pymalloc` ke numbers (arena/pool size), small-int cache aur string interning ke rules **CPython ke implementation details** hain jo version/platform/build ke saath badalte hain. Neeche ke numbers 3.14.6 ke hain; apne version par khud chalake dekho.
> **Code files:** `day11/sizes.py`, `day11/records_memory.py`, `day11/is_experiments.py` (type hints ke saath, `mypy --strict` pass).

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum seekhenge ki Python memory kaise use karta hai: private heap, object overhead (`sys.getsizeof`), `pymalloc` (arenas → pools → blocks), `tracemalloc`, small int cache (-5 se 256), string interning (`sys.intern`), constant folding, aur wo sawal ki "`a is b` kabhi True kabhi False kyun?".

**Kyun:** Python me ek chhota data bhi bhaari hota hai (ek int 28 bytes!). 100,000 patient records ko dict/tuple/class me rakhne ka memory farak MBs ka hota hai, jo bade datasets, embeddings/chunks aur agent state me matter karta hai. Aur `is` ke surprising behaviour ko samajhna interview aur debugging dono me kaam aata hai.

---

## 2. Theory

### 2.1 Private heap, object overhead, `sys.getsizeof`

**Concept:** Python ke saare objects ek **private heap** me rehte hain, jise interpreter khud manage karta hai (tum `malloc/free` nahi likhte). Har object me data ke alawa **header (overhead)** hota hai: refcount aur type pointer (Day 10), aur object-specific fields.

**JS/PHP comparison:** JS (V8) me small integers (SMI) pointer ke andar hi encode ho jaate hain (alag allocation nahi). PHP 7+ me int `zval` ke andar inline hota hai. Python me **har int ek poora heap object** hai, isliye ek int 28 bytes leta hai (C me 4-8).

`sys.getsizeof(obj)` us object ka **apna** size bytes me deta hai (3.14.6, 64-bit):

```python
import sys
for label, o in [("None", None), ("int 0", 0), ("int 2**30", 2**30), ("int 10**100", 10**100),
                 ("float", 1.5), ("str ''", ""), ("str 'a'", "a"), ("str 'é'", "é"), ("str '😀'", "😀"),
                 ("list []", []), ("list [1,2,3]", [1, 2, 3]), ("tuple (1,2,3)", (1, 2, 3)),
                 ("dict {}", {}), ("dict 3 keys", {"a": 1, "b": 2, "c": 3}), ("object()", object())]:
    print(f"{label:16} {sys.getsizeof(o):4}")
```
```
None               16
int 0              28
int 2**30          32
int 10**100        72
float              24
str ''             41
str 'a'            42
str 'é'            61
str '😀'            64
list []            56
list [1,2,3]       88
tuple (1,2,3)      72
dict {}            64
dict 3 keys       184
object()           16
```
Kya dikha:
- `int` **arbitrary precision** hai (Day 3), isliye badi value ke saath size badhta hai (30-bit "digits" me store hota hai).
- Khaali `str` bhi **41 bytes**; ASCII string me har char +1 byte. Non-ASCII me **char width badalti hai** (PEP 393): latin-1 range (`é`) = 1 byte/char, `€` = 2 bytes/char, emoji `😀` = **4 bytes/char** (`"😀" * 10` → 100 bytes, `"€" * 10` → 78 bytes, `"é" * 10` → 67 bytes; single `"é"` 61 hai jo thoda anomaly lagta hai). Pura string ek hi width use karta hai, sabse chaure char ke hisaab se.
- `list [1,2,3]` = 88 (header 56 + 3 pointers x 8 = 24, aur kuch extra capacity), `tuple (1,2,3)` = 72 (tuple chhota hai kyunki resize nahi hota).

**Under the hood: `getsizeof` shallow hai.** Container ke items ka size nahi jodta, sirf pointers ka:
```python
big = [list(range(1000)) for _ in range(10)]
print(sys.getsizeof(big))                                    # 184   (10 pointers + header)
print(sys.getsizeof(big[0]), sum(sys.getsizeof(x) for x in big[0]))   # 8056 28000
```
Ek list me 1000 ints: list ka apna size 8056, par un 1000 int objects ka **28,000 bytes alag** (wo ints list ke "andar" nahi, heap me alag hain, list me sirf unke pointers hain). Poora size nikalne ke liye recursive jodna padta hai:
```python
def deep_size(obj, seen=None):
    seen = set() if seen is None else seen
    if id(obj) in seen:
        return 0                       # shared object do baar mat gino
    seen.add(id(obj))
    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        size += sum(deep_size(k, seen) + deep_size(v, seen) for k, v in obj.items())
    elif isinstance(obj, (list, tuple, set, frozenset)):
        size += sum(deep_size(i, seen) for i in obj)
    return size

rec = {"mrn": "P001", "name": "SYN, JOHN", "age": 54}
print(sys.getsizeof(rec), deep_size(rec))     # 184 440
```
Ek chhota 3-field record: dict **184** bytes, par saath ke strings/ints milake **440** bytes. (Ye `deep_size` ek approximation hai; instance `__dict__`/`__slots__` wale custom objects ko nahi sambhalta.)

**Common mistake / gotcha:** `getsizeof(big_list)` dekh ke sochna ki "meri list 8 KB ki hai". Wo sirf pointer array hai. Asli memory ke liye `tracemalloc` (2.3) ya recursive size.

---

### 2.2 `pymalloc`: arenas → pools → blocks (diagram level)

**Concept:** Python objects bahut saare aur chhote hote hain. Har ek ke liye OS ka `malloc` call karna slow hota. Isliye CPython ka apna chhota-object allocator hai: **`pymalloc`**. 512 bytes tak ke objects isse aate hain; usse bade seedha C `malloc` se.

Teen layers:
```
Arena  (ek bada chunk, OS se liya: 1 MiB in 3.14.6)
 └── Pool   (arena ka tukda: 16 KiB, ek pool me SIRF ek size class ke blocks)
      └── Block  (asli object ki jagah: size class 16, 32, 48, ... 512 bytes)
```
- Request aati hai, e.g., 40 bytes ka object → size class **48** → us class ke kisi pool me khaali **block** do.
- Pool bharne par naya pool; saare pools bhare to naya arena.
- Object free hone par block us pool ki free-list me wapas (OS ko nahi); poora **arena** khaali ho jaye tab hi OS ko lautta hai (isliye memory aksar "wapas nahi jaati").

Mere 3.14.6 par `sys._debugmallocstats()` (kuch lines):
```
Small block threshold = 512, in 32 size classes.

class   size   num pools   blocks in use  avail blocks
    0     16           1              31           990
    1     32           2             728           292
    2     48           8            2500           220
    3     64          25            6178           197
...
# arenas allocated current         =                    2
2 arenas * 1048576 bytes/arena     =            2,097,152
# bytes in allocated blocks        =            1,466,128
21 unused pools * 16384 bytes      =              344,064
```
Matlab: 32 size classes (16 ke steps me), 1 MiB arenas, 16 KiB pools (Ye sizes alag versions/builds me alag ho sakte hain; sirf diagram level, jaisa roadmap me hai).

**JS/PHP comparison:** V8 ka generational heap aur PHP ka Zend MM (chunks/pages/bins) isi tarah ke size-class allocators hain: concept same, details alag.

**Under the hood:** Isi wajah se **memory fragmentation** hoti hai: ek arena me ek bhi live object bacha ho to poora arena OS ko wapas nahi ja sakta. Bade objects (>512 bytes, jaise bade list/dict ya bytes) C `malloc` se aate hain. `PYTHONMALLOC=malloc` environment variable se pymalloc ko bypass karke seedha system allocator use kar sakte ho (debugging/valgrind ke liye).

**Common mistake / gotcha:** `del big_list` ke baad Task Manager me process memory ka girna na dekh kar sochna "leak hai". Freed memory pymalloc/malloc ke andar reuse ke liye bachi rehti hai; OS ko tabhi lautti hai jab poora arena/block free ho. Memory "kahan gayi" jaanne ke liye `tracemalloc`, na ki process RSS.

---

### 2.3 `tracemalloc` intro

**Concept:** Standard library ka tool jo batata hai ki **kitni memory kis line ne allocate ki**.

```python
import tracemalloc

tracemalloc.start()
before = tracemalloc.get_traced_memory()[0]
data = [{"id": i, "mrn": f"MRN{i:06d}", "age": 20 + i % 60} for i in range(100_000)]
cur, peak = tracemalloc.get_traced_memory()
print(f"list of 100k dicts: {(cur - before) / 1e6:.1f} MB, peak {peak / 1e6:.1f} MB")

snap = tracemalloc.take_snapshot()
for stat in snap.statistics("lineno")[:2]:
    print(stat)

del data
print(f"after del: {(tracemalloc.get_traced_memory()[0] - before) / 1e6:.2f} MB")
tracemalloc.stop()
```
```
list of 100k dicts: 27.4 MB, peak 27.4 MB
.../c.py:13: size=26.1 MiB, count=399672, average=69 B
.../c.py:15: size=229 B, count=4, average=57 B
after del: 0.02 MB
```
- `get_traced_memory()` = (abhi ka, peak) bytes.
- `take_snapshot().statistics("lineno")` = line-wise allocation: us ek line ne ~4 lakh objects (dict, 2 strings, ints...) banaye, average 69 bytes.
- `del data` ke baad (Python-level) traced memory ~0 par aa gayi: tracemalloc sirf Python objects dekhta hai, **process RSS nahi**.

**Under the hood:** `tracemalloc` Python ke memory allocators me hook lagata hai (har allocation ka traceback store karta hai), isliye program **dheema** hota hai aur extra memory leta hai: sirf debugging/profiling ke time chalao, production me nahi. (`python -X tracemalloc` ya `PYTHONTRACEMALLOC` env se bhi shuru hota hai.)

**Common mistake / gotcha:** `tracemalloc.start()` **pehle** call karna zaroori hai, jo allocation start ke pehle ho chuki wo trace nahi hoti. Aur numbers ko process memory (Task Manager) se mat milao: dono alag chiz napte hain.

---

### 2.4 Small int cache, string interning, constant folding

**Concept:** Python kuch objects ko **share/reuse** karta hai taaki memory aur time bache:

1. **Small int cache:** `-5` se `256` tak ki ints pehle se bani hui singleton objects hain; `int` har baar naya object nahi banata.
2. **String interning:** Kuch strings (khaas kar identifier-jaisi: letters, digits, underscore) ka **ek hi shared copy** rakha jaata hai, jise `is` se compare karna possible hota hai.
3. **Constant folding / constant deduplication:** compiler `24*60*60` ko `86400` bana deta hai, aur ek hi code block me same constant ek hi object bana deta hai.

**Small ints (runtime par bane hue, taaki compiler ka dakhal na ho):**
```python
def make_int(n): return int(str(n))
for n in (-6, -5, 0, 256, 257, 1000):
    print(n, make_int(n) is make_int(n))
```
```
-6 False
-5 True
0 True
256 True
257 False
1000 False
```
Cache ki range `[-5, 256]` hai (3.14.6 par dekhi). Is range ke baahar har baar naya object.

**Par ek chaal:** compile time par ek hi code block me same constant dobara naya nahi banta:
```python
a = 257
b = 257
print(a is b)       # True  (compiler ne ek hi constant object bana diya)
```
Isliye REPL aur script me `x = 1000; y = 1000; x is y` aksar `True` aata hai, par function-call se bane `make_int(1000) is make_int(1000)` `False` hai. **Ye wahi "kabhi True kabhi False" ka raaz hai.**

**Strings:**
```python
import sys

def make_str(*parts): return "".join(parts)

s1 = make_str("hel", "lo")
s2 = "hello"
print(s1 == s2, s1 is s2)               # True False   (runtime par bani string alag object)
print(sys.intern(s1) is s2)             # True         (intern ne interned table wala object diya)

t1 = make_str("hello", " ", "world"); t2 = make_str("hello", " ", "world")
print(t1 is t2, sys.intern(t1) is sys.intern(t2))     # False True

ns1, ns2 = {}, {}
exec("v = 'hello world'", ns1); exec("v = 'hello world'", ns2)
print(ns1["v"] is ns2["v"])             # False  (alag compile, space wali string)
exec("v = 'hello'", ns1); exec("v = 'hello'", ns2)
print(ns1["v"] is ns2["v"])             # True   (identifier-jaisi string intern hoti hai)
```
- **Identifier-jaisi** (sirf letters/digits/underscore) string literals compile time par **automatically intern** hoti hain (kyunki variable/attribute names, dict keys me bahut aate hain).
- Space/special character wali strings automatic intern nahi hoti (par same code block me ek hi constant hone se `is` True aa sakta hai).
- Runtime par **banayi hui** strings (`join`, `+`, `input`, file se padhi) interned nahi hoti.
- **`sys.intern(s)`** manually intern karta hai: wo string ke liye ek hi canonical object deta hai.

**Constant folding:**
```python
def day_seconds(): return 24 * 60 * 60
print(day_seconds.__code__.co_consts)        # (24, 86400)   -> multiplication runtime par hota hi nahi

def big_repeat(): return "x" * 5, "x" * 5000
consts = big_repeat.__code__.co_consts
print("xxxxx" in consts)                     # True   ('x'*5 compile time par fold)
print(any(isinstance(c, str) and len(c) == 5000 for c in consts))   # False (limit ke upar, runtime par)
```
Compiler chhote constant expressions fold kar deta hai (bade results ke liye limit hoti hai, taaki `.pyc` file na phool jaye).

**JS/PHP comparison:** JS me strings value ki tarah behave karte hain aur `===` unki value compare karta hai: koi identity ka sawal hi nahi. Python me `is` identity hai, isliye string/int par `is` ka result **implementation detail** pe tika hai.

**Under the hood:** Small ints CPython startup par ek fixed array me bante hain; `int` creation unhi ko return karta hai. Interned strings ek global dict (interned table) me rehti hain: `sys.intern` pehle table me dhoondhta hai, mila to wahi object lauta deta hai, nahi mila to table me daalta hai. Is vajah se interned strings ka comparison pointer-compare se ho jaata hai: tez dict lookup (attribute names/keys ke liye). Compile time par code object ke saare constants ko merge/dedup kiya jaata hai.

**Common mistake / gotcha:** `is` ko value compare karne ke liye use karna (Day 10). Aaj ka gyaan: `is` kabhi kabhi `True` aayega **sirf is wajah se** ki interpreter ne objects share kar diye; ye kal ke version me badal sakta hai. **Rule wahi:** `==` value ke liye, `is` sirf `None`/singletons ke liye.

**Practical use of interning:** Jab bahut saare duplicate strings memory me ho (jaise 1 lakh records ke `status`/`icd10_code` fields, runtime par file/JSON se padhe):
```python
import sys, tracemalloc

def build(intern: bool):
    tracemalloc.start()
    out = []
    for i in range(100_000):
        s = "".join(["ICD-", str(i % 100)])      # runtime string, sirf 100 distinct values
        out.append(sys.intern(s) if intern else s)
    cur, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return cur, len(set(map(id, out)))

print(build(False))    # (5490928, 100000)  -> 1 lakh alag string objects, ~5.5 MB
print(build(True))     # (805665, 100)      -> sirf 100 objects, ~0.8 MB
```
Roughly 5.5 MB se 0.8 MB. (Isi kaam ke liye ek simple dict (`seen.setdefault(s, s)`) bhi chalta hai aur `sys.intern` ke baare me docs kehte hain ki ye mainly dict-key lookup tez karne ke liye hai; isko har jagah chipkana zaroori nahi.)

---

### 2.5 100,000 records ka memory: dict vs tuple vs class

Roadmap ka hook: synthetic records (id, mrn, age) ko alag-alag structures me rakho aur dekho kitna memory lagta hai. Maine har ek me 100,000 records banaye aur `tracemalloc` se naapa (3.14.6):

```
dict                 273.9 bytes/record  ( 27.4 MB for 100,000)
tuple                161.9 bytes/record  ( 16.2 MB for 100,000)
namedtuple           169.9 bytes/record  ( 17.0 MB for 100,000)
class                185.9 bytes/record  ( 18.6 MB for 100,000)
class + __slots__    145.9 bytes/record  ( 14.6 MB for 100,000)
dataclass            185.9 bytes/record  ( 18.6 MB for 100,000)
```
Seekh:
- **dict sabse bhaari** (~274 B/record), kyunki har record ka apna hash table hota hai (keys ka overhead).
- **tuple** ~162 B: sirf 3 pointers + header; par fields ka naam nahi, index se access (`rec[1]`).
- **namedtuple** tuple jitna hi halka, aur naam se access bhi (`rec.mrn`).
- **Plain class aur `@dataclass`** ~186 B (dono ek jaise, kyunki dataclass bhi ek aam class hai).
- **`__slots__`** wali class sabse halki (~146 B) kyunki per-instance `__dict__` hi nahi banta (`hasattr(obj, "__dict__")` → `False`).
- In sab me **fields ke andar ke strings/ints** (`MRN000123` ~ 55 B, int ~ 28-32 B) ka size shamil hai, wo sab structures me same hai: isiliye farak itna dramatic nahi (dict ke "extra" ~110 B/record ka farak aata hai).

**Dhyan:** ye 3.14.6 par synthetic data par ek measurement hai. Python 3.11+ ne instance attributes ko compact "inline values" me rakhna shuru kiya, isliye pehle ke versions ki tulna me class instances kam bhaari hain. Apne version aur apne data shape par khud naapo. Aur sirf memory hi nahi, access speed, readability, aur validation (Pydantic) bhi decide karte hain ki kya use karna hai. `__slots__` aur dataclass ka poora detail OOP phase (Phase 3) me.

---

## 3. Hands-on

Roadmap task: **alag-alag objects ka size napo; `tracemalloc` se script ki memory track; `is` experiments explain.**

**Pehle khud try karo.** `day11/` me teen files banao:
1. `sizes.py`: `getsizeof` table (None, ints, strs, list/tuple/dict) aur ek `deep_size(obj)` function (recursive, `seen` set ke saath).
2. `records_memory.py`: 100,000 synthetic records (id, mrn, age) ko dict, tuple, namedtuple, class, class+`__slots__`, dataclass me banao, har ek ka bytes/record `tracemalloc` se napo.
3. `is_experiments.py`: runtime ints (`-6, -5, 0, 256, 257, 1000`) par `is`; runtime strings par `is` vs `==` vs `sys.intern`; constant folding ke consts dekho. **Har result ke saath likho ki aisa kyun aaya.**
4. `uvx mypy --strict day11/` pass karao.

<details>
<summary>Solution (`day11/*.py`, verified)</summary>

**`sizes.py`**
```python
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
```
Output: table upar 2.1 jaisi, aakhri line `record shallow: 184 deep: 440`.

**`records_memory.py`**
```python
import tracemalloc
from collections import namedtuple
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

N = 100_000
Row = namedtuple("Row", "id mrn age")


class Plain:
    def __init__(self, id: int, mrn: str, age: int) -> None:
        self.id, self.mrn, self.age = id, mrn, age


class Slotted:
    __slots__ = ("id", "mrn", "age")

    def __init__(self, id: int, mrn: str, age: int) -> None:
        self.id, self.mrn, self.age = id, mrn, age


@dataclass
class DC:
    id: int
    mrn: str
    age: int


def makers() -> dict[str, Callable[[int], Any]]:
    def parts(i: int) -> tuple[int, str, int]:
        return i, f"MRN{i:06d}", 20 + i % 60  # synthetic data

    return {
        "dict": lambda i: dict(zip(("id", "mrn", "age"), parts(i))),
        "tuple": lambda i: parts(i),
        "namedtuple": lambda i: Row(*parts(i)),
        "class": lambda i: Plain(*parts(i)),
        "class + __slots__": lambda i: Slotted(*parts(i)),
        "dataclass": lambda i: DC(*parts(i)),
    }


def measure(make: Callable[[int], Any]) -> float:
    tracemalloc.start()
    data = [make(i) for i in range(N)]
    current, _peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del data
    return current / N


if __name__ == "__main__":
    for name, make in makers().items():
        per_record = measure(make)
        print(f"{name:18} {per_record:6.1f} bytes/record  ({per_record * N / 1e6:5.1f} MB for {N:,})")
```
Output: wahi table jo 2.5 me hai (3.14.6).

**`is_experiments.py`**
```python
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
```
Output (`uv run day11/is_experiments.py`):
```
runtime ints (is):
     -6 -> False
     -5 -> True
      0 -> True
    256 -> True
    257 -> False
   1000 -> False
same code block me 257: True (compiler ne ek hi constant bana diya)
runtime 'hello' is literal: False | ==: True
sys.intern(runtime) is literal: True
runtime 'hello world' x2: False | after intern: True
alag compile, space wali string: False
alag compile, identifier-jaisi string: True
24*60*60 consts: (24, 86400)
'x'*5 compile time par fold hua: True
'x'*5000 fold hua: False (limit ke upar, runtime par banega)
```
`uvx mypy --strict day11/` → `Success: no issues found in 3 source files`.

**Har result ka kaaran:**
- `-5..256` cache ki wajah se `True`; `-6` aur `257+` runtime par naye objects, `False`.
- `a = 257; b = 257` ek hi code block ke constants, compiler ne merge kiye, isliye `True`.
- Runtime `join` se bani `"hello"` interned literal se alag object (`is` False), par `sys.intern` ne literal wala object lauta diya.
- Space wali string alag `compile` me alag object (`False`); `'hello'` jaisi identifier-jaisi string interned, isliye alag compile me bhi `True`.
- `24*60*60` compile time par `86400`; `'x'*5` fold hua, `'x'*5000` limit se bada, isliye runtime par.
</details>

### Extra Practice 1 (Easy)
`sys.getsizeof("a" * n)` n = 0, 1, 10, 100 ke liye print karo aur batao har extra character kitna bytes badhata hai. Phir `"é"`, `"€"` aur `"😀"` ke saath `n = 10` aur `100` try karo (slope nikaalo).

<details>
<summary>Solution</summary>

```python
import sys
print([sys.getsizeof("a" * n) for n in (0, 1, 10, 100)])      # [41, 42, 51, 141]
for ch in ("a", "é", "€", "😀"):
    print(ch, [sys.getsizeof(ch * n) for n in (1, 10, 100)])
```
```
a [42, 51, 141]
é [61, 67, 157]
€ [60, 78, 258]
😀 [64, 100, 460]
```
`n = 10` se `n = 100` tak slope (90 extra chars par kitna badha): ASCII `(141-51)/90` = **1 byte/char**, `é` `(157-67)/90` = **1**, `€` `(258-78)/90` = **2**, emoji `(460-100)/90` = **4**. Ye PEP 393 hai: poori string ek hi width (1/2/4 bytes per char) me store hoti hai, sabse chaure char ke hisaab se. (Single `"é"` ka 61 thoda alag dikhta hai (baaki strings se 3 bytes zyada), maine iska karan check nahi kiya; isliye slope `n = 10` ke baad se naapo.)
</details>

### Extra Practice 2 (Medium)
`"".join(["ICD-", str(i % 100)])` se 100,000 strings banao (100 distinct values). `tracemalloc` se memory napo: (a) aise hi, (b) `sys.intern` ke saath. Result aur kaaran explain karo.

<details>
<summary>Solution</summary>

Code aur output section 2.4 ke "Practical use of interning" me hai: `(5490928, 100000)` bina intern ke (1 lakh alag string objects, ~5.5 MB), aur `(805665, 100)` intern ke saath (sirf 100 objects, ~0.8 MB). Kaaran: bina intern ke har `join` ek naya string object banata hai, sirf 100 distinct values hone par bhi. `sys.intern` har baar interned table se wahi canonical object deta hai, to 1 lakh references 100 objects ko point karte hain. (Ek simple dict `seen.setdefault(s, s)` se bhi lagbhag wahi saving mili (~0.81 MB, 100 objects), to dono me se kuch bhi use kar sakte ho.)
</details>


---

## 4. AI Connection

**1. Chunks/records ki memory.** RAG me hazaron-lakhon text chunks aur unka metadata (dict) memory me rakhte ho. Dict-per-record ~274 B overhead hota hai (upar naapa); tuple/namedtuple/slots class se kam. Bahut bade data ke liye numpy/pandas/Arrow jaise columnar formats aur Pydantic models (jo validation dete hain) alag trade-off hain: ye aage ke phases me (yahan "not verified").

**2. Repeated strings.** LLM chat `messages` me `role` ("user", "assistant", "system"), tool names, ICD-10 codes, status fields baar-baar aate hain. Agar wo runtime par JSON se bane hon, har record apni alag string copy rakhta hai; `sys.intern` ya ek `dict.setdefault` se unhe share karne par memory bachti hai (2.4: ~5.5 MB → ~0.8 MB 1 lakh records par).

**3. Tokens ka size.** `getsizeof(str)` bytes batata hai (emoji 4 bytes/char), jabki LLM ka cost/limit **tokens** me hota hai: dono alag cheezein hain; string ka memory size aur token count ko mat milao (tokens Phase 8 me).

**4. Memory leaks debug.** Agent ya long-running service me memory kyun badh rahi hai: `tracemalloc` snapshots compare karna (Day 12 me detail) pehla kadam hai.

---

## 5. Interview Questions

**Q1. `x = 256; y = 256; x is y` aur `x = 257; y = 257` me farak kyun? `a is b` kabhi True kabhi False kyun?**

<details>
<summary>Answer</summary>

CPython `-5..256` ki ints ko pehle se banakar cache karta hai, isliye runtime par bani in values ke liye `is` `True` aata hai; iske bahar har baar naya int object. Upar se, ek hi code block ke andar same constant (`257`) compiler merge kar deta hai, isliye wahan `is` `True` bhi aa sakta hai. Strings ke liye identifier-jaisi literals interned hoti hain, runtime par bani strings nahi (jab tak `sys.intern` na ho). Ye sab implementation details hain, isliye value ke liye `==` use karo, `is` sirf `None`/singleton ke liye.
</details>

**Q2. `sys.getsizeof` kya batata hai aur kya nahi? Python ek int ko itni memory kyun deta hai?**

<details>
<summary>Answer</summary>

`getsizeof` object ka apna (shallow) size deta hai, andar ke referenced objects ka nahi, isliye `getsizeof([...1000 ints...])` sirf pointer array ka hai. Python me har int ek poora heap object hai (refcount + type pointer + digits), isliye `int` ~28 bytes hai (arbitrary precision ki wajah se value ke saath badhta bhi hai). Asli footprint ke liye `tracemalloc` ya recursive size.
</details>

**Q3. `pymalloc` kya hai? Arena, pool aur block kya hain?**

<details>
<summary>Answer</summary>

CPython ka chhote objects (<= 512 bytes) ke liye apna allocator, taaki har object ke liye OS `malloc` na bulana pade. Memory arenas me OS se aati hai, arena pools me bantta hai (har pool ek size class ke blocks rakhta hai), aur pool blocks me (objects ki asli jagah). Free hua block pool me reuse hota hai; poora arena khaali ho tab hi OS ko wapas jaata hai, isliye `del` ke baad process memory aksar turant kam nahi hoti. (Sizes: 3.14.6 par arena 1 MiB, pool 16 KiB; versions me badalte hain.)
</details>

---

**Agla step:** `day11/` ko `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 12 start karo"**.
