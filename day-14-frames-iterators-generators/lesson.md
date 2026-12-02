# Day 14: Frames, Iterators & Generators

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 2, Day 14
>
> **Verified on:** Windows, CPython 3.14.6 (normal, GIL wala build), uv 0.11.29, mypy 2.4.1. Saare examples chalaye hain; outputs asli hain.
> **Zaroori note:** Frame objects ke attributes (`f_lasti`, `gi_frame`...), `dis` ke opcode naam aur recursion-limit ke exact numbers CPython ke implementation details hain. Memory/time ke numbers is machine ke hain; **trend** seekho, exact number nahi.
> **Code files:** `day14/frames_and_generators.py` (saare chhote demos) aur `day14/claims_pipeline.py` (hands-on, badi file ka generator pipeline). Dono `mypy --strict` pass.

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum seekhenge: **frame objects aur call stack** (`sys._getframe`, `inspect`, recursion limit), **iterator protocol** (`__iter__`, `__next__`, `for` loop andar se kaise chalta hai), aur **generators** (`yield`, frame suspend/resume, `send`, `close`, `yield from` halka sa).

**Kyun:** Badi files, lambe datasets, ya LLM ka token-by-token streaming jab bhi "sab kuch ek saath memory me nahi laana" ho, generators ka kaam hota hai. Aaj ka hands-on dikhata hai ki same kaam ke liye poori file memory me padhne par **~1.1 GB** lagta hai aur generator pipeline me **~0.15 MB**. Aur Day 51 ka SSE streaming, Day 32 ke async generators isi par khade hain.

---

## 2. Theory

### 2.1 Frames, call stack, recursion limit, `inspect`

**Concept:** Jab bhi koi function call hota hai, Python us call ke liye ek **frame** banata hai: ek chhota record jisme us call ke **local variables**, "ab kaunsi instruction chal rahi hai", aur **kisne mujhe bulaya (peeche wala frame)** ka pointer hota hai. Frames ek chain banate hain jise **call stack** kehte hain. Function return karte hi uska frame hat jaata hai.

Analogy: ek rasoi me har order ke liye alag **order slip** (frame) banti hai: us slip par us order ki saari tayyari (locals) likhi hoti hai. Ek order ke andar doosra sub-order aaye (function ke andar function) to uski nayi slip upar rakh di jaati hai; khatam hone par hata di jaati hai. Sabse upar wali slip hi "abhi chal rahi" hai.

**JS/PHP comparison:** JS aur PHP ka bhi call stack hota hai. JS me limit par `RangeError: Maximum call stack size exceeded` aata hai (limit engine ke stack size par tikti hai). Python me ek **configurable recursion limit** hai (default 1000) aur limit par `RecursionError`. Python me **tail-call optimization nahi hai** (recursion ko loop me nahi badalta).

Call stack ko apni aankh se dekho:

```python
import sys

def frame_chain():
    chain = []
    f = sys._getframe()               # abhi ka frame
    while f is not None:
        chain.append((f.f_code.co_name, f.f_lineno))
        f = f.f_back                  # kisne bulaya
    return chain

def level_b(): return frame_chain()
def level_a(): return level_b()

print(level_a())
```
```
[('frame_chain', 12), ('level_b', 18), ('level_a', 22), ('<module>', 104)]
```
Chain: `frame_chain` ← `level_b` ← `level_a` ← `<module>` (poora script ka top-level code bhi ek frame hai). Har frame ke paas `f_code` (code object, Day 9), `f_lineno` (abhi kaunsi line), `f_locals`, `f_globals`, `f_back`.

`inspect` module ye sab asaan banata hai:
```python
import inspect
def deep(): return [(fi.function, fi.lineno) for fi in inspect.stack()[:4]]
def mid():  return deep()
print(mid())      # [('deep', 21), ('mid', 22), ('<module>', 23)]

def show():
    fr = inspect.currentframe()
    print(fr.f_code.co_name, fr.f_locals, fr.f_back.f_code.co_name)
def caller():
    x = 10; y = "hi"
    show()
```
**Traceback = frames ki chain:** jab exception aati hai, traceback object frames ki wahi chain hai (`tb_next`), isliye error me poora "kisne kisko bulaya" dikhta hai:
```python
def inner(): raise ValueError("x")
def outer(): inner()
try:
    outer()
except ValueError as e:
    tb = e.__traceback__
    names = []
    while tb:
        names.append(tb.tb_frame.f_code.co_name); tb = tb.tb_next
    print(names)          # ['<module>', 'outer', 'inner']
```
(Day 12 me bataya tha ki traceback frame ko, aur frame locals ko zinda rakhta hai: yahi chain hai.)

**Recursion limit:**
```python
import sys
print(sys.getrecursionlimit())        # 1000

depth = 0
def probe(n):
    global depth
    depth = n
    probe(n + 1)

try:
    probe(0)
except RecursionError as e:
    print("RecursionError:", e, "| depth:", depth)
# RecursionError: maximum recursion depth exceeded | depth: 998
```
Limit 1000 hai par `probe` sirf **998** tak gaya (997 mere `day14/frames_and_generators.py` ke run me), kyunki kuch frames pehle se stack par hain (`<module>` aur calling function). `sys.setrecursionlimit(50)` karke maine dekha: `depth` 48 tak gaya.

**Under the hood:** Har call ke liye CPython ek frame banata hai jisme (1) code object ka reference, (2) locals ki fast array (Day 9 ka `LOAD_FAST`), (3) value stack (bytecode ka operand stack), (4) agli instruction ka position, aur (5) `f_back` hota hai. Python 3.11+ me frames ko cheap rakhne ke liye interpreter inhe ek alag data stack me rakhta hai aur **frame ka Python object (`FrameType`) tabhi banata hai jab tum use maangte ho** (`sys._getframe`, traceback, `inspect`). Ye optimization hai; meri jaankari ke hisaab se, aur maine iske andar ka C code nahi dekha, isliye exact detail version ke docs me dekho.

**Common mistake / gotcha:**
1. **Gehri recursion par `RecursionError`.** Neeche ek 1500-gehre nested list ko recursive `yield from` se flatten karne par limit tooti:
```python
def flat(x):
    if isinstance(x, list):
        for i in x:
            yield from flat(i)
    else:
        yield x

nested = 1
for _ in range(1500):
    nested = [nested]
list(flat(nested))        # RecursionError: maximum recursion depth exceeded
```
**Fix:** `sys.setrecursionlimit` bahut badhane se bacho (C stack khatam ho kar process crash kar sakta hai). Behtar: recursion ko **loop + explicit stack** se badlo:
```python
def flat_iter(x):
    stack = [iter([x])]
    while stack:
        for item in stack[-1]:
            if isinstance(item, list):
                stack.append(iter(item))
                break
            yield item
        else:
            stack.pop()

print(list(flat_iter(nested)))     # [1]   (1500 gehre par bhi chalta hai)
```
2. `sys._getframe` aur `f_locals` debugging/tools ke liye hain, normal code me nahi (underscore wala function implementation detail hai).

---

### 2.2 Iterator protocol: `__iter__`, `__next__`

**Concept:** Do alag cheezein:
- **Iterable:** jis par `for` chal sake (`list`, `str`, `dict`, file...). Uska `__iter__()` ek iterator deta hai.
- **Iterator:** jo ek-ek karke value deta hai: uska `__next__()` agli value deta hai, aur khatam hone par **`StopIteration`** uthata hai. Iterator ka `__iter__()` khud ko return karta hai.

```python
lst = [10, 20, 30]
it = iter(lst)                        # list ka alag iterator object
print(type(it).__name__, iter(it) is it, iter(lst) is lst)
# list_iterator True False
print(next(it), next(it), next(it))   # 10 20 30
try:
    next(it)
except StopIteration:
    print("StopIteration")
print(list(it))                       # []   <- iterator khatam, dobara khaali
```
**`for` loop andar se aisa chalta hai** (Day 9 ke bytecode me `GET_ITER` aur `FOR_ITER` isi ke liye the):
```python
def my_for(iterable, body):
    it = iter(iterable)               # GET_ITER
    while True:
        try:
            x = next(it)              # FOR_ITER
        except StopIteration:
            break
        body(x)

my_for("ab", print)                   # a, b
```
**Apna iterator banao (protocol haath se):**
```python
class Countdown:
    def __init__(self, n): self.n = n
    def __iter__(self): return self                 # iterator: khud ko lauta do
    def __next__(self):
        if self.n <= 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1

c = Countdown(2)
print(list(c), list(c))               # [2, 1] []   (ek baar chalta hai, phir khatam)

class Reusable:
    def __init__(self, n): self.n = n
    def __iter__(self): return iter(range(self.n, 0, -1))   # har baar NAYA iterator

r = Reusable(3)
print(list(r), list(r))               # [3, 2, 1] [3, 2, 1]
```
`Countdown` **iterator** hai (ek hi pass), `Reusable` **iterable** hai (har `for` par naya iterator). Isi liye `list` baar baar loop ho sakti hai, par `zip(...)`/generator sirf ek baar.

**Aur kuch jo iterator hain:**
- File object khud iterator hai (`iter(f) is f` → `True`): `for line in f` ek-ek line padhta hai, poori file memory me nahi.
- `map`, `zip`, `enumerate`, `reversed`, `range` ka iterator, dict ke `.keys()/.items()` ke iterators **lazy** hain: kuch tabhi chalta hai jab `next` maango.
```python
m = map(print, [1, 2])
print("nothing yet")      # pehle ye
list(m)                   # ab 1, 2 print hote hain
```
- `iter(callable, sentinel)`: callable ko baar baar call karta hai jab tak sentinel na mile (chunked reading ka common pattern):
```python
import io
buf = io.BytesIO(b"x" * 10)
print([len(c) for c in iter(lambda: buf.read(4), b"")])    # [4, 4, 2]
```
- **Purana tareeqa:** sirf `__getitem__` (0, 1, 2... index) wali class par bhi `iter()` chal jaata hai (jab tak `IndexError` na aaye); naye code me `__iter__` likho.

**JS/PHP comparison:** JS ka iterator protocol bahut milta-julta hai: `[Symbol.iterator]()` aur `next()` jo `{ value, done }` object deta hai. Python me `next()` value seedhi deta hai aur khatam hone par **exception (`StopIteration`)** uthata hai. JS ka `for...of` ≈ Python ka `for x in`. PHP me `Iterator` interface aur `foreach` hota hai.

**Under the hood:** `iter(x)` `type(x).__iter__` bulata hai, `next(it)` `type(it).__next__`. C level par ye type ke slots (`tp_iter`, `tp_iternext`) hain, isliye built-in iterators bahut tez hain. `StopIteration` sirf "ab aur nahi" ka signal hai: `for` use khud pakad leta hai aur tumhe dikhta nahi.

**Common mistake / gotcha:**
1. **Iterator ko do baar loop karna:** pehli baar me khatam, doosri baar khaali, bina error ke:
```python
g = (x for x in range(3))
print(list(g), list(g), sum(g))       # [0, 1, 2] [] 0
```
2. **`bool(generator)` hamesha `True`:** `bool(x for x in [])` bhi `True` hota hai (object khali nahi hai). Check ke liye pehla element `next(g, None)` se lo.
3. `Countdown` jaisi class me `__iter__` self lautane ka matlab hai ki wo ek-pass wala hai: agar baar baar loop chahiye to `Reusable` jaisa naya iterator do.

---

### 2.3 Generators: `yield`, frame suspend/resume

**Concept:** Generator function ek aisa function hai jisme **`yield`** hai. Use call karne par body **chalti nahi**: ek **generator object** milta hai (jo ek iterator hai). Har `next()` par body agle `yield` tak chalti hai, value deti hai aur **wahin ruk jaati hai**, apne locals ke saath. Agla `next()` wahin se aage chalata hai.

```python
def counter():
    n = 0
    while True:
        n += 1
        yield n               # yahan ruko, n lauta do

g = counter()                 # kuch chala nahi
print(next(g), next(g), next(g))   # 1 2 3
```
Normal function `return` par khatam ho jaata hai aur uska frame hat jaata hai. Generator **`yield` par suspend** hota hai aur uska **frame zinda rehta hai**: `n` ki value bachi rehti hai.

**Generator ki states** (`inspect.getgeneratorstate`):
```python
import inspect

def two_step():
    got = yield 1
    print("   andar mila:", got)
    got = yield 2
    print("   andar mila:", got)
    return "done"

g = two_step()
print(inspect.getgeneratorstate(g))          # GEN_CREATED   (body abhi chali hi nahi)
print(next(g), inspect.getgeneratorstate(g)) # 1 GEN_SUSPENDED
print(g.gi_frame.f_back)                     # None   <- suspend hone par ye call stack me nahi hai!
print(g.send("A"))                           #    andar mila: A   phir 2
try:
    g.send("B")                              #    andar mila: B   phir return "done"
except StopIteration as e:
    print(e.value, inspect.getgeneratorstate(g))   # done GEN_CLOSED
```
- **`GEN_CREATED` → `GEN_SUSPENDED` ↔ (chalte waqt `GEN_RUNNING`) → `GEN_CLOSED`.**
- Suspended generator ka frame **call stack me nahi hota** (`f_back` `None`), par **heap me zinda** hai (`g.gi_frame.f_locals` se locals dekh sakte ho: `{'n': 2}` maine counter par dekha).
- Generator me `return value` → `StopIteration(value)` (`e.value`). Aam `for` loop me ye value nazar nahi aati; `yield from` use pakadta hai (neeche).

**`send()`:** `yield` ek **expression** hai, to bahar se value andar bheji ja sakti hai. Pehli baar `next()`/`send(None)` hi chalta hai (generator pehle `yield` tak pahunchna chahiye):
```python
g = counter()
g.send(5)
# TypeError: can't send non-None value to a just-started generator
```
Chhota "running average" coroutine-style generator (`send` se value aati hai, `yield` se average jaata hai):
```python
def running_average():
    total, count, average = 0.0, 0, 0.0
    while True:
        value = yield average
        total += value
        count += 1
        average = total / count

avg = running_average()
next(avg)                                    # priming: pehle yield tak le jao
print([round(avg.send(v), 2) for v in (10, 20, 60)])    # [10.0, 15.0, 30.0]
```

**`close()` aur `throw()`:** `g.close()` generator ke andar `GeneratorExit` uthata hai, isliye `try/finally` ka cleanup chalta hai. `g.throw(Exc)` exception generator ke andar daalta hai.
```python
def guarded():
    try:
        yield 1
        yield 2
    finally:
        print("   cleanup chala (close() ya khatam hone par)")

gg = guarded()
print(next(gg))          # 1
gg.close()               #    cleanup chala ...
print(inspect.getgeneratorstate(gg))    # GEN_CLOSED
```
(Ye LLM streaming me "client disconnect par stream band karo" ka base hai, section 4 me.)

**`yield from`:** ek generator doosre generator ko **delegate** karta hai: inner ki saari values bahar nikalta hai, `send`/`throw` aage pass karta hai, aur inner ka `return` value `yield from` expression ki value ban jaata hai.
```python
def inner():
    x = yield 1
    yield x
    return "inner-result"

def outer():
    r = yield from inner()
    print("  inner returned", r)
    yield 3

g = outer()
print(next(g), g.send("S"), next(g))
#   inner returned inner-result
# 1 S 3
```
Tree/nested structure ko flatten karna iska classic use hai: `yield from flatten(item)`.

**Generator expression:** list comprehension ka lazy version: `(x * 2 for x in range(n))` (square bracket ki jagah round). List banane ki jagah ek generator object deta hai (**200 bytes**, n kitna bhi ho). Maine 10 lakh numbers ka `sum` dono tareeqon se naapa:
```
sizeof(generator expr) = 200 bytes | sizeof(range(1_000_000)) = 48 bytes
sum([i * 2 for i in range(n)])  peak memory 40.4 MB
sum(i * 2 for i in range(n))    peak memory 0.0036 MB
```

**Laziness dekho (interleaved):** pipeline ke stages ek-ek item par saath saath chalte hain, ek stage poori khatam hokar doosra shuru nahi hota:
```python
def source():
    for i in range(3):
        print(f"  produce {i}"); yield i

def double(it):
    for x in it:
        print(f"  double {x}"); yield x * 2

for v in double(source()):
    print("consume", v)
```
```
  produce 0
  double 0
consume 0
  produce 1
  double 1
consume 2
  produce 2
  double 2
consume 4
```
Har item pehle source se nikla, double hua, consume hua, tab agla item nikla. Ye wahi hai jo badi file ko line by line process karne ko memory-safe banata hai (section 3).

**JS/PHP comparison:** JS `function*` aur `yield`, `gen.next(value)` bilkul isi tarah kaam karte hain (aur `yield*` ≈ `yield from`). PHP 5.5+ me `yield` aur `Generator` class hai. Python me asli fark `StopIteration.value` aur `yield from` ke return value ka hai.

**Under the hood:** (`dis.dis(two_step)` ka 3.14.6 output, Day 9 wala tareeqa):
```
RETURN_GENERATOR           <- function call par body chalane ke bajay generator object bana ke lauta do
POP_TOP
RESUME  0
...
LOAD_SMALL_INT 1
YIELD_VALUE    0           <- value bahar, frame suspend
RESUME  5                  <- next()/send() par yahin se wapas
STORE_FAST     0 (x)       <- send() ki value yahin x me aati hai
...
RETURN_VALUE               <- return "done" -> StopIteration(value)
```
Matlab: generator function ke bytecode me function ke shuru me `RETURN_GENERATOR` hota hai (isliye call par kuch chalta nahi), aur har `yield` par `YIELD_VALUE` frame ko suspend karta hai. Generator object ke andar uska frame (locals + value stack + abhi kahan tha) heap par rehta hai; `next()` use dubara chalata hai. Isliye ek generator ke locals `list` bhar jaane par bhi zinda rehte hain jab tak generator zinda hai (Day 12: refcount).

**Common mistake / gotcha:**
1. **`StopIteration` generator ke andar uthana:** Python 3.7+ me (PEP 479) wo `RuntimeError` ban jaata hai:
```python
def bad():
    yield 1
    raise StopIteration
list(bad())        # RuntimeError: generator raised StopIteration
```
Generator khatam karna ho to bas `return` karo.
2. **Generator expression me sirf pehla iterable turant evaluate hota hai, baaki naam late bind hote hain** (Day 6 ke closure wala gotcha):
```python
y = 5
g = (y * x for x in range(2))
y = 100
print(list(g))        # [0, 100]   <- y ki value tab dekhi jab chali, 5 nahi
```
3. **Generator ko do baar chalana** (2.2) aur **recursive generator par recursion limit** (2.1).
4. **Generator me lambi chalne wali cheez ya file khuli chhodna:** file wala generator `with open(...)` ke andar rakho (hands-on me hai), aur khatam na ho to `close()` ya garbage collection par file band hoti hai.
5. **Class-based iterator vs generator:** generator zyada chhota aur tez bhi tha. `sum` ke saath 2 lakh numbers x 5 baar maine naape: class iterator ~0.30s, generator ~0.13s (is machine par; trend: generator me `__next__` ka Python-level overhead nahi).

---

## 3. Hands-on: 1 GB claims file ko generator pipeline se line-by-line process karo

Roadmap task: **1GB file ko generator pipeline se line-by-line process karo.** Hook: bahut badi synthetic claims file ka generator pipeline; LLM token streaming ka base.

**Pehle khud try karo.** `day14/claims_pipeline.py` me:
1. `make_synthetic_file(path, target_mb)`: synthetic claims CSV banao (`claim_id,payer,cpt,amount,status`, status `PAID/DENIED/PENDING`), kuch kharab lines bhi (jaise `garbled,line`). **Temp folder me banao** (repo me nahi) aur ant me delete karo.
2. **Lazy pipeline** (har stage ek generator):
   `read_lines(path)` → `parse_claims(lines, stats)` (kharab line `stats["bad_lines"]` me gino aur chhodo) → `only_denied(claims)` → payer-wise denied count aur total amount.
3. **Eager version:** poori file `read_text().splitlines()` se memory me, list of claims, list of denied. Dono ka result **barabar** hona chahiye.
4. `tracemalloc` se dono ka **peak memory** naapo. (`tracemalloc` code ko dheema karta hai, isliye time ko asli speed mat samjho.)
5. `itertools.batched` se denied claims ke batches (jaise LLM/embedding API batching) aur `break` karke dikhao ki baaki file padhi hi nahi gayi.
6. Sabse pehle chhoti file (100 MB) par chalao, phir badi (1 GB) par sirf lazy version.

<details>
<summary>Solution (`day14/claims_pipeline.py`, verified)</summary>

```python
"""Badi synthetic claims file ko generator pipeline se line-by-line process karna.

Chalao:  uv run day14/claims_pipeline.py [size_in_MB]     (default 100)
- File temp folder me banti hai aur ant me delete ho jaati hai (repo me nahi rehti).
- Eager version (poori file memory me) sirf <= 300 MB par chalta hai.
Data synthetic hai: koi real patient/PHI nahi.
"""

import sys
import tempfile
import time
import tracemalloc
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from itertools import batched
from pathlib import Path

PAYERS = ("AETNA", "BCBS", "CIGNA", "UHC", "MEDICARE")
CPTS = ("99213", "99214", "93000", "71046", "80053")

type Claim = tuple[str, str, str, float, str]  # (claim_id, payer, cpt, amount, status)


def make_synthetic_file(path: Path, target_mb: int) -> int:
    """claim_id,payer,cpt,amount,status. Har 100,000vi line jaan-boojh ke kharab."""
    target = target_mb * 1024 * 1024
    written = 0
    i = 0
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        while written < target:
            rows: list[str] = []
            for _ in range(10_000):
                i += 1
                if i % 100_000 == 0:
                    rows.append("garbled,line")
                    continue
                status = "DENIED" if i % 7 == 0 else ("PENDING" if i % 11 == 0 else "PAID")
                amount = 50 + (i * 37) % 900 + (i % 100) / 100
                rows.append(f"CLM{i:09d},{PAYERS[i % 5]},{CPTS[(i * 7) % 5]},{amount:.2f},{status}")
            chunk = "\n".join(rows) + "\n"
            f.write(chunk)
            written += len(chunk)
    return i


# ---------- LAZY: generator pipeline (har stage ek generator) ----------
def read_lines(path: Path) -> Iterator[str]:
    with open(path, encoding="utf-8") as f:  # file object khud lazy iterator hai
        for line in f:
            yield line.rstrip("\n")


def parse_claims(lines: Iterable[str], stats: Counter[str]) -> Iterator[Claim]:
    for line in lines:
        parts = line.split(",")
        if len(parts) != 5:
            stats["bad_lines"] += 1
            continue
        claim_id, payer, cpt, amount, status = parts
        yield claim_id, payer, cpt, float(amount), status


def only_denied(claims: Iterable[Claim]) -> Iterator[Claim]:
    return (c for c in claims if c[4] == "DENIED")


def lazy_report(path: Path) -> tuple[Counter[str], dict[str, float], Counter[str]]:
    stats: Counter[str] = Counter()
    denied_count: Counter[str] = Counter()
    denied_amount: dict[str, float] = {}
    pipeline = only_denied(parse_claims(read_lines(path), stats))
    for _, payer, _, amount, _ in pipeline:
        denied_count[payer] += 1
        denied_amount[payer] = denied_amount.get(payer, 0.0) + amount
    return denied_count, denied_amount, stats


# ---------- EAGER: poori file memory me ----------
def eager_report(path: Path) -> tuple[Counter[str], dict[str, float], Counter[str]]:
    stats: Counter[str] = Counter()
    lines = path.read_text(encoding="utf-8").splitlines()  # poori file + saari lines
    claims: list[Claim] = []
    for line in lines:
        parts = line.split(",")
        if len(parts) != 5:
            stats["bad_lines"] += 1
            continue
        claim_id, payer, cpt, amount, status = parts
        claims.append((claim_id, payer, cpt, float(amount), status))
    denied = [c for c in claims if c[4] == "DENIED"]
    denied_count: Counter[str] = Counter()
    denied_amount: dict[str, float] = {}
    for _, payer, _, amt, _ in denied:
        denied_count[payer] += 1
        denied_amount[payer] = denied_amount.get(payer, 0.0) + amt
    return denied_count, denied_amount, stats


def batches_for_llm(path: Path, size: int, limit: int) -> list[int]:
    """Denied claims ko `size` ke batches me (jaise LLM/embedding API batching). Sirf pehle `limit` batches."""
    stats: Counter[str] = Counter()
    out: list[int] = []
    for batch in batched(only_denied(parse_claims(read_lines(path), stats)), size):
        out.append(len(batch))
        if len(out) == limit:
            break  # baaki file padhi hi nahi gayi
    return out


def peak_working_set_mb() -> float | None:
    """Process ki OS-level peak memory (sirf Windows par; tracemalloc se alag, poori process ka peak)."""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes

    class Counters(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    kernel32 = ctypes.WinDLL("kernel32")
    psapi = ctypes.WinDLL("psapi")
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE  # argtypes/restype zaroori, warna call fail hota hai
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    counters = Counters()
    counters.cb = ctypes.sizeof(Counters)
    ok = psapi.GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb)
    return counters.PeakWorkingSetSize / 1e6 if ok else None


def timed[T](label: str, fn: Callable[[], T]) -> T:
    """tracemalloc ke bina (tez): sirf time + process ka OS-level peak memory."""
    t0 = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - t0
    peak = peak_working_set_mb()
    peak_text = f"{peak:.0f} MB" if peak is not None else "n/a"
    print(f"{label:6} time {elapsed:6.2f}s | process peak memory (OS) {peak_text}")
    return result


def measure[T](label: str, fn: Callable[[], T]) -> T:
    tracemalloc.start()
    t0 = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label:6} time {elapsed:6.2f}s (tracemalloc ke saath) | peak memory {peak / 1e6:9.2f} MB")
    return result


if __name__ == "__main__":
    size_mb = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "claims.csv"
        t0 = time.perf_counter()
        n = make_synthetic_file(path, size_mb)
        print(f"file: {path.stat().st_size / 1e6:.0f} MB, {n:,} lines (banane me {time.perf_counter() - t0:.1f}s)")

        if size_mb <= 300:
            e_count, e_amount, e_stats = measure("eager", lambda: eager_report(path))
            l_count, l_amount, l_stats = measure("lazy", lambda: lazy_report(path))
        else:  # bahut badi file: tracemalloc bahut slow, isliye OS-level peak
            l_count, l_amount, l_stats = timed("lazy", lambda: lazy_report(path))
        if size_mb <= 300:
            assert (e_count, e_amount, e_stats) == (l_count, l_amount, l_stats)
            print("eager aur lazy ka result same hai")
        else:
            print("(eager skip: itni badi file poori memory me nahi laate)")
        print("bad lines:", l_stats["bad_lines"])
        for payer in sorted(l_count):
            print(f"  {payer:9} denied={l_count[payer]:>8,}  amount={l_amount[payer]:>14,.2f}")

        t0 = time.perf_counter()
        sizes = batches_for_llm(path, size=50, limit=3)
        print(f"pehle 3 batches {sizes} sirf {time.perf_counter() - t0:.4f}s me (file ka sirf shuru padha)")
```

**100 MB par run (`uv run day14/claims_pipeline.py 100`; time `tracemalloc` ki wajah se kaafi inflated hai):**
```
file: 105 MB, 2,800,000 lines (banane me 12.5s)
eager  time  87.12s (tracemalloc ke saath) | peak memory   1116.01 MB
lazy   time  45.66s (tracemalloc ke saath) | peak memory      0.15 MB
eager aur lazy ka result same hai
bad lines: 28
  AETNA     denied=  79,996  amount= 39,836,400.00
  BCBS      denied=  80,000  amount= 39,997,900.00
  CIGNA     denied=  80,000  amount= 40,159,400.00
  MEDICARE  denied=  80,000  amount= 40,081,100.00
  UHC       denied=  80,000  amount= 39,920,500.00
pehle 3 batches [50, 50, 50] sirf 0.0031s me (file ka sirf shuru padha)
```
**1 GB par run (`uv run day14/claims_pipeline.py 1024`, sirf lazy, `tracemalloc` ke bina; 2.87 crore lines, file banane me hi ~100s lagte hain):**
```
file: 1074 MB, 28,670,000 lines (banane me 99.4s)
lazy   time  54.98s | process peak memory (OS) 22 MB
(eager skip: itni badi file poori memory me nahi laate)
bad lines: 286
  AETNA     denied= 819,102  amount=407,894,627.55
  BCBS      denied= 819,143  amount=409,559,280.58
  CIGNA     denied= 819,143  amount=411,205,197.56
  MEDICARE  denied= 819,143  amount=410,402,717.57
  UHC       denied= 819,143  amount=408,755,900.59
pehle 3 batches [50, 50, 50] sirf 0.0026s me (file ka sirf shuru padha)
```
**Kya dikha:**
- **Eager ~1116 MB peak, 105 MB file ke liye** (**~10x file ka size**): kyunki file ka text (~105 MB), phir 28 lakh **alag `str` objects** (har line ek object, Day 11 ka object overhead), phir parsed tuples/floats/strings sab ek saath memory me hain. Python me "file ka size = memory ka size" nahi hota.
- **Lazy sirf ~0.15 MB peak:** ek time par ek line (aur uska ek tuple). File kitni bhi badi ho, memory wahi rehti hai (1 GB run me poori process ki OS-level peak memory **22 MB** rahi; khaali Python interpreter khud ~20 MB leta hai, maine naapa).
- **1 GB file (2.87 crore lines) par bhi process ki peak memory sirf 22 MB** (OS ka naapa hua; Windows par). Eager version maine 1 GB par **chalaya nahi**: 100 MB par ~10x lagne ke hisaab se ~10 GB lagta (ye sirf andaza hai, chalake dekha nahi).
- Dono ka **result bilkul same** (assert pass, 100 MB par).
- **Time ka matlab:** 87s vs 46s `tracemalloc` ki wajah se hai (har allocation par bookkeeping); ye asli speed nahi hai. Generators ka maqsad **memory** bachana hai, time ka fayda chhota-mota (aur kabhi nahi) ho sakta hai.
- `batched(...)` + `break`: pehle 3 batches sirf **0.003s** me aa gaye, kyunki baaki file padhi hi nahi gayi. Ye laziness ka doosra fayda hai: "pehle kuch results chahiye" par poori file nahi padhni.
- 28 kharab lines (har 100,000vi) crash kiye bina gine gaye (Day 7 ka error-handling soch).

`day14/frames_and_generators.py` me ek jagah saare chhote demos hain (frame chain, recursion depth, `Countdown`/`Reusable`, generator states + `send`, `yield from`, `close()`); output:
```
1 frame chain: [('frame_chain', 12), ('level_b', 18), ('level_a', 22), ('<module>', 104)]
2 recursion limit: 1000 | asal depth jahan RecursionError aaya: 997
3 iterator protocol:
   iter(it) is it: True | next: 10 20
   Countdown list: [2, 1] dobara: [] (iterator ek baar chalta hai)
   Reusable: [3, 2, 1] [3, 2, 1]
4 generator states + send:
   GEN_CREATED
   next -> 1 GEN_SUSPENDED | gi_frame.f_back: None
   andar mila: A
   send('A') -> 2
   andar mila: B
   StopIteration.value: done GEN_CLOSED
5 running average: [10.0, 15.0, 30.0]
6 yield from flatten: [1, 2, 3, 4, 5]
7 close() par finally:
   first: 1
   cleanup chala (close() ya khatam hone par)
   GEN_CLOSED
```
`uvx mypy --strict day14/` → `Success: no issues found in 2 source files`.
</details>

### Extra Practice 1 (Easy)
Ek **infinite** generator `fibonacci()` likho (0, 1, 1, 2, 3, 5...). Pehle 10 numbers `itertools.islice` se nikalo. `list(fibonacci())` kyun nahi chalana chahiye? Aur 50 se chhote saare Fibonacci numbers kaise nikaloge?

<details>
<summary>Solution</summary>

```python
from itertools import islice, takewhile

def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

print(list(islice(fibonacci(), 10)))                         # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
print(list(takewhile(lambda x: x < 50, fibonacci())))         # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```
`list(fibonacci())` kabhi khatam nahi hoga (infinite generator): memory bharti rahegi. `islice` pehle `n` items leke ruk jaata hai, `takewhile` condition tootne par. Generator lazy hai, isliye infinite sequence par bhi kaam ho jaata hai.
</details>

### Extra Practice 2 (Medium)
`fake_llm_stream(text)` generator likho jo text ke har word ko token ki tarah `yield` kare (`"word "`). Usme `try/finally` rakho jo "stream closed" print kare. Client **3 token ke baad disconnect** ho jaye (loop me `stream.close()` + `break`): dikhao ki `finally` chala. Poora stream bhi chalao.

<details>
<summary>Solution</summary>

```python
from collections.abc import Generator

def fake_llm_stream(text: str) -> Generator[str, None, str]:
    try:
        for word in text.split():
            yield word + " "
    finally:
        print("\n[stream closed, resources released]")
    return "stop"

stream = fake_llm_stream("Patient has type 2 diabetes mellitus with neuropathy")
out = []
for i, tok in enumerate(stream):
    out.append(tok)
    if i == 2:
        stream.close()          # client disconnect: GeneratorExit -> finally
        break
print("".join(out))             # Patient has type

print("".join(fake_llm_stream("a b c")))    # poora chala, finally ant me bhi chala
```
Output:
```

[stream closed, resources released]
Patient has type 

[stream closed, resources released]
a b c 
```
`close()` generator ke andar `GeneratorExit` uthata hai, `finally` chal jaata hai (connection/lock/model call wahi band hota hai), aur baaki tokens kabhi **bane hi nahi**. Real streaming API me "client chala gaya to LLM call cancel" isi soch par hota hai (Day 52).
</details>

---

## 4. AI Connection

**1. Token streaming ka base.** LLM API response ko token-by-token bhejti hai; tumhara code usse generator ki tarah `for token in stream:` padhta hai, aur FastAPI SSE (Day 51) me wahi generator seedha `StreamingResponse` me jaata hai (async version `async def` + `async for`, Day 32). Upar ka `fake_llm_stream` isi ka mock hai. Asli API Phase 8 me aayegi (is code me koi real API call nahi).

**2. Client disconnect par cancel.** User ne browser band kiya to `stream.close()` jaisa kuch chalna chahiye taaki LLM ko paise dete na rahein: `finally` me cleanup (Day 52 ka timeout/cancel pattern).

**3. Badi datasets ka pipeline.** JSONL/CSV (Day 24) ki lakhon lines: `read_lines → parse → filter → batched(...) → embedding API` pipeline, memory flat. `itertools.batched` (Day 23) se 100-100 ke batch banana wahi `batches_for_llm` wala pattern hai.

**4. Embedding/RAG ingestion (Phase 9).** Documents ko ek-ek karke chunk karke vector store me daalna: poori corpus list me nahi, generator se. (Ye roadmap ka plan hai, abhi maine RAG code nahi chalaya.)

**5. Cost control.** Pipeline lazy ho to pehle 20 results dekh kar `break` kar sakte ho, baaki records par LLM call ka paisa kharch hi nahi hota (jaise `batches_for_llm` ne baaki file nahi padhi).

---

## 5. Interview Questions

**Q1. Iterable aur iterator me kya farak hai? `for` loop andar se kaise chalta hai?**

<details>
<summary>Answer</summary>

Iterable wo hai jiska `__iter__()` iterator deta hai (list, str, dict, file). Iterator wo hai jiska `__next__()` agli value deta hai, khatam hone par `StopIteration` uthata hai, aur uska `__iter__()` khud ko return karta hai; iterator ek baar chalta hai. `for x in obj` pehle `it = iter(obj)` (`GET_ITER`), phir baar baar `next(it)` (`FOR_ITER`) chalata hai aur `StopIteration` par ruk jaata hai. List iterable hai (baar baar loop), generator iterator hai (ek baar).
</details>

**Q2. Generator kaise pause/resume hota hai? `yield` aur `return` me kya farak hai?**

<details>
<summary>Answer</summary>

Generator function call par body nahi chalti, ek generator object milta hai jisme function ka frame (locals, value stack, abhi ka instruction) heap par rehta hai. `next()`/`send()` frame ko resume karte hain, wo agle `yield` tak chalta hai (`YIELD_VALUE`), value deta hai, aur frame suspend ho jaata hai (call stack me nahi rehta par zinda rehta hai). `return` generator ko khatam karta hai aur value `StopIteration.value` me jaati hai; `yield` suspend karta hai, khatam nahi. `send()` se value andar `yield` expression ki jagah aati hai; `close()` `GeneratorExit` uthata hai jisse `finally` chalta hai.
</details>

**Q3. `RecursionError` kyun aata hai? Kaise bachte ho?**

<details>
<summary>Answer</summary>

Har function call ek frame banata hai aur Python Python-level frames ki depth ko `sys.getrecursionlimit()` (default 1000) tak seemit rakhta hai, taaki C stack overflow aur crash na ho; limit par `RecursionError`. Python tail-call optimization nahi karta. Bachne ke tareeqe: recursion ko loop + explicit stack/queue se badlo (maine 1500-gehre nested list par `flat_iter` dikhaya), problem ko iterative ya generator-based banao, ya agar sach me zaroori ho to limit dhyan se thodi badhao (bahut badhane par C stack ka crash ka khatra).
</details>

---

**Agla step:** `day14/` ko `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 15 start karo"** (Phase 2 ka last din: GIL, profiling, Phase 2 revision).
