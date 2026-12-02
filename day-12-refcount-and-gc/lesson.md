# Day 12: Reference Counting + Garbage Collector

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 2, Day 12
>
> **Verified on:** Windows, CPython 3.14.6 (normal build, GIL wala), uv 0.11.29, mypy 2.4.1. Saare examples chalaye hain; outputs asli hain.
> **Roadmap ki chetavani:** *naye versions me GC design badal raha hai, apne version ke docs dekho.* Maine 3.14.6 par `gc.get_threshold()` = `(2000, 10, 10)` aur 3 generations (`gc.get_stats()` me 3 entries) dekhe. Jo cheezein neeche "3.14.6 par dekha" ke saath hain wo version-specific hain; `gc` module ka docs apne version ka padho.
> **Code files:** `day12/refcount_demo.py`, `day12/cycle_gc.py`, `day12/patient_cache.py`, `day12/leak_hunt.py` (type hints ke saath, `mypy --strict` pass).

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum dekhenge ki Python memory **free** kaise karta hai: reference counting (incref/decref, `sys.getrefcount`, `del` ka asli matlab, `__del__`), `weakref`, circular references aur generational garbage collector (`gc.get_threshold`, `gc.collect`), aur memory leak debugging (`tracemalloc`).

**Kyun:** Long-running agent/FastAPI service me memory ka dheere dheere badhna (leak) real production problem hai: cache, global list, callbacks, chat history jo kabhi saaf nahi hoti. Healthcare me patient records ka cache jo kabhi khaali nahi hota, server ko OOM tak le jaata hai. Ye samajhna ki object **kab** free hota hai, debugging ki buniyaad hai.

---

## 2. Theory

### 2.1 Reference counting: incref/decref, `sys.getrefcount`

**Concept:** CPython ka **primary** memory-freeing tareeqa: har object ke andar ek counter (`ob_refcnt`, Day 10) hai jo batata hai ki **kitne references us object ko point karte hain**. Counter 0 hua to object **turant** free ho jaata hai.

- **incref (+1):** naya naam bind hua (`b = a`), container me rakha gaya (`lst.append(a)`, `d["k"] = a`), argument ke roop me pass hua.
- **decref (-1):** naam `del` hua, rebind hua (`a = something_else`), function scope khatam hua, container khud free hua.

**JS/PHP comparison:** JS (V8) **tracing GC** use karta hai (kab free hoga, tay nahi, GC chalne par). PHP bhi refcount karta hai (aur cycles ke liye alag collector), is liye Python ka model PHP jaisa hai. Farak ye hai: **CPython me objects ka free hona deterministic hai** (refcount 0 → usi line par), JS me nahi.

```python
import sys

class Rec:
    def __init__(self, name): self.name = name
    def __del__(self): print(f"  __del__ {self.name}")

r = Rec("A")
print(sys.getrefcount(r))       # 2   (naam r + getrefcount ka apna argument)
holder = [r];   print(sys.getrefcount(r))    # 3   (list me daala)
registry = {"k": r}; print(sys.getrefcount(r))   # 4   (dict me daala)
del holder;     print(sys.getrefcount(r))    # 3
registry.clear(); print(sys.getrefcount(r))  # 2
```
(Ye module-level par chalaya; neeche gotcha dekho.)

**Under the hood:** `Py_INCREF` / `Py_DECREF` C macros har assignment/pass/return par chalte hain; jab `ob_refcnt` 0 hota hai to `tp_dealloc` chalta hai (memory pymalloc ko lautti hai, Day 11) aur **us object ke andar ke saare references bhi decref hote hain** (chain reaction: ek bada structure ek saath free). `sys.getrefcount(x)` ka result hamesha **asli se +1** hota hai kyunki call ka argument khud ek temporary reference hai.

**Common mistake / gotcha:** Refcount ke absolute numbers par bharosa karna. Maine dekha: **3.14.6 me function ke *andar* `sys.getrefcount(a)` ek kam dikhata hai** (`def g(): a = []; return sys.getrefcount(a)` → `1`, module-level par `2`). Mera andaza (maine verify nahi kiya): naye interpreter me local variable ka "borrowed" load (Day 9 ka `LOAD_FAST_BORROW`) incref skip kar deta hai. Aur `None`/chhoti ints jaise "immortal" objects ka count fixed hota hai (Day 10). Isliye **sirf badlaav dekho** (+1 har naye holder par), absolute number nahi.

---

### 2.2 `del` ka asli matlab, `__del__`

**Concept:** `del x` **naam hataata hai** (decref), **object ko delete nahi karta**. Object tab hi free hoga jab uska refcount 0 ho.

```python
r = Rec("A")
b = r
del r                          # naam r hata; object abhi zinda (b point kar raha hai)
print("alive:", b.name)        # alive: A
del b                          # refcount 0 -> turant free
#   __del__ A                  <- is line par hi chala (deterministic)
```
Aur bhi jagah jahan refcount 0 hota hai:
```python
x = Rec("B"); x = Rec("C")     # rebind: B ka refcount 0 -> __del__ B turant
x = None                       #                          -> __del__ C turant

def scope():
    t = Rec("D")               # function khatam hote hi t ka naam gaya -> __del__ D
scope()
```
```
  __del__ B
  __del__ C
  __del__ D
```
**`__del__`** ek **finalizer** hai: object free hone se thodi der pehle chalta hai. Ye C++ destructor jaisa lagta hai par bharosemand cleanup ka tool nahi hai:
- CPython me refcount 0 par turant chalta hai (upar dekha), **par ye language ki guarantee nahi** (PyPy me alag).
- `__del__` me exception aaye to wo **ignore** ho jaati hai (sirf warning print hoti hai: `Exception ignored while calling deallocator ...`), program chalta rehta hai.
- Interpreter band hote waqt order/timing pe bharosa nahi kar sakte.
- Cycle me `__del__` wale objects ko bhi ab GC free karta hai (3.4+, PEP 442; neeche 2.5 me dekhna).

**Isliye cleanup ke liye `with`/`try-finally` ya `weakref.finalize` use karo** (file/DB connection ko `__del__` ke bharose mat chhodo; Day 7 ka `with open(...)` isi liye hai).

**Exception ka traceback bhi object ko zinda rakhta hai:**
```python
def boom():
    obj = Rec("E")
    raise ValueError("x")
try:
    boom()
except ValueError as e:
    print("caught")            # E abhi zinda: e.__traceback__ frame ko pakde hai, frame obj ko
# except block khatam hote hi e delete hua -> traceback gaya -> frame gaya -> obj free
#   __del__ E                  <- "caught" ke BAAD, block ke end par
```
Isiliye `except ... as e` ke baad `e` automatically delete hota hai (Day 7), taaki traceback ke through reference-cycle/lamba zinda na rahe. Agar `e` ko kahin store kar liya (`saved = e`) to **poore frames ke saath locals zinda rahenge** (common leak).

**Under the hood:** `del x` ka bytecode `DELETE_NAME`/`DELETE_FAST` hai: sirf naam ki slot khaali karta hai aur decref karta hai. `__del__` CPython me type ke `tp_finalize` slot se chalta hai, jo dealloc se pehle ek baar call hota hai.

**Common mistake / gotcha:** (1) "`del obj` memory free kar deta hai" ya "`__del__` ko zimmedari se cleanup ke liye use karna". (2) Ye sochna ki `del` ke baad `__del__` hamesha turant chalega: sirf tab jab koi aur reference na bacha ho (cycle me nahi chalega, neeche dekho).

---

### 2.3 `weakref`

**Concept:** **Weak reference** object ko point karta hai **par refcount nahi badhata**. Object kisi aur ne zinda rakha ho to weakref se mil jaata hai; sab strong references khatam hone par object free ho jaata hai aur weakref `None` dene lagta hai.

```python
import weakref

class Patient:
    def __init__(self, mrn): self.mrn = mrn

p = Patient("P1")
r = weakref.ref(p)
print(r() is p, sys.getrefcount(p))      # True 2    (weakref ne refcount nahi badhaya)
del p
print(r())                                # None      (object free ho gaya)
```
Callback bhi mil sakta hai:
```python
q = Patient("P2")
r2 = weakref.ref(q, lambda ref: print("  callback: P2 gone"))
del q                                     # callback: P2 gone
```
**Kaam ki cheezein:**
- `weakref.ref(obj)`: ek weak pointer; `r()` call karne par object ya `None`.
- `weakref.WeakValueDictionary`: dict jiski **values** weak hain: value free hui to entry khud hat jaati hai.
- `weakref.WeakKeyDictionary`, `WeakSet`: keys/members weak.
- `weakref.finalize(obj, func, *args)`: cleanup callback jo `__del__` se zyada bharosemand hai (interpreter exit par bhi chalta hai).
- `weakref.WeakMethod`: bound method ke liye (normal `ref` bound method par bekaar hai kyunki bound method temporary object hai).

```python
cache = weakref.WeakValueDictionary()
a = Patient("A"); b = Patient("B")
cache["A"] = a; cache["B"] = b
print(sorted(cache), len(cache))          # ['A', 'B'] 2
del a
print(sorted(cache), len(cache))          # ['B'] 1     (A ki entry khud gayab)
print(cache.get("A"))                     # None
```
**Sab objects par weakref nahi lagta:** (verified)
```
list  -> cannot create weak reference to 'list' object
int   -> cannot create weak reference to 'int' object
str   -> ... 'str' object     tuple -> ...     dict -> ...
```
Sirf aam class instances aur functions jaisi cheezein weakref-able hain. `list` ka **subclass** ho sakta hai (`class L(list): pass` → `weakref.ref(L())` chalta hai). `__slots__` wali class me weakref ke liye `__weakref__` slot batana padta hai:
```python
class S:  __slots__ = ("a",)               # weakref.ref(S()) -> TypeError
class S2: __slots__ = ("a", "__weakref__") # theek
```
**JS/PHP comparison:** JS me `WeakRef` aur `WeakMap`/`WeakSet`/`FinalizationRegistry` hain; PHP me `WeakReference` aur `WeakMap` (8.0+). Concept same.

**Under the hood:** Weak references ek alag list me object ke saath jude hote hain (`__weakref__` slot). Jab object ka refcount 0 hota hai to dealloc se pehle saare weakrefs clear hote hain aur callbacks chalte hain.

**Common mistake / gotcha:** Weak cache ko "normal cache" samajhna: entry tabhi tak jab tak koi aur object ko strong pakde hai. **Cache ki tarah kaam nahi karta jab sab users chhod dein** (hands-on me dekhoge). Weakref `str`/`int`/`dict` par lagane ki koshish bhi `TypeError`.

---

### 2.4 Circular references aur GC

**Concept:** **Cycle**: A, B ko point karta hai aur B, A ko: dono ka refcount kabhi 0 nahi hota, chahe program me kahin koi naam bacha ho ya nahi. Refcount akela inhe free nahi kar sakta.

```python
import gc, sys, weakref

class Node:
    def __init__(self, name): self.name = name; self.other = None
    def __del__(self): print(f"  __del__ {self.name}")

gc.collect()                         # pehle ka kachra saaf
gc.disable()                         # automatic GC band: sirf refcount ki limit dekhna hai
n1, n2 = Node("n1"), Node("n2")
n1.other, n2.other = n2, n1          # cycle
probe = weakref.ref(n1)              # weakref refcount nahi badhata
del n1, n2
print("zinda?", probe() is not None)           # True   <- koi naam nahi bacha, phir bhi zinda!
print("collected:", gc.collect())              # __del__ n1, __del__ n2, phir 2
print("zinda?", probe() is not None)           # False
gc.enable()
```
Output (mere 3.14.6 run ka `day12/cycle_gc.py`):
```
refcount n1: 2 (naam + n2.other + argument; function ke andar 3.14 me ek kam dikh sakta hai)
del ke baad zinda? True <- refcount 0 nahi hua, cycle ki wajah se
  __del__ n1
  __del__ n2
gc.collect() ne mile unreachable objects: 2 | zinda? False
```
**Generational GC:** `gc` module ka **cycle collector** ek background-sa kaam karta hai: wo **container objects** (list, dict, class instances...) ke graph me dekhta hai ki kaun se objects ab "reachable" nahi hain (kisi live naam/root se nahi pahunchte) aur unhe free karta hai. Idea: **zyada tar objects jaldi mar jaate hain** ("generational hypothesis"), isliye naye objects ko baar-baar aur purane ko kam dekhte hain.
- 3 generations: gen0 (naye), gen1, gen2 (purane). Jo object collection se bach jaata hai wo agli generation me **promote** hota hai.
- **Threshold:** `gc.get_threshold()` → mere 3.14.6 par `(2000, 10, 10)`. Matlab: tracked objects ki (allocations − deallocations) gen0 me 2000 se badhe to gen0 collect; gen0 10 baar collect ho to gen1; gen1 10 baar to gen2.
- `gc.get_count()` abhi ke counters batata hai:
```python
gc.collect()
print(gc.get_count())                          # (0, 0, 0)
junk = [[] for _ in range(3000)]
print(gc.get_count(), gc.get_stats()[0]["collections"])   # (1006, 1, 0) 4
```
3000 naye list banane se counter badha, gen0 ki ek collection (automatic) chali, aur gen1 ka counter 1 hua. (Exact numbers version aur kaam ke hisaab se badalte hain.)
- `gc.collect()` poori (ya `gc.collect(generation)`) manual collection chalata hai aur **unreachable objects ki ginti** return karta hai.
- `gc.disable()` / `gc.enable()` / `gc.isenabled()` automatic collection on/off (refcounting off nahi hoti, wo hamesha chalti hai).
- `gc.freeze()`: abhi ke saare tracked objects ko GC se bahar kar do (fork se pehle copy-on-write friendly banane ke liye, docs ke hisaab se).

**Kaun se objects GC track karta hai?** Sirf wo jo **doosre objects ko refer kar sakte hain** (containers):
```python
gc.is_tracked([])          # True
gc.is_tracked(1)           # False
gc.is_tracked("abc")       # False
gc.is_tracked((1, 2))      # False   (sirf atomic items wali tuple untrack ho jaati hai)
gc.is_tracked((1, []))     # True
```
`int`/`str`/`float` kabhi cycle nahi bana sakte, isliye GC unhe dekhta hi nahi (isse GC ka kaam kam hota hai).

**Under the hood:** Cycle detection ka basic algorithm: har tracked object ka `gc_refs = refcount` copy karo; container ke andar ke references ke liye `gc_refs` me se ghatao (internal references). Jin objects ka `gc_refs` phir bhi > 0 hai unhe **bahar se kisi ne pakda hai** (reachable roots); un se pahunchne wale sab reachable. Baaki sab unreachable = cycle garbage, free karo. (Ye diagram level hai; C-level details roadmap me nahi.)

Callbacks se GC ko observe bhi kar sakte ho:
```python
log = []
def cb(phase, info): log.append((phase, info["generation"], info["collected"]))
gc.callbacks.append(cb)
for _ in range(3):
    a, b = C(), C(); a.x = b; b.x = a        # 3 cycles
gc.collect(); gc.callbacks.remove(cb)
print(log)      # [('start', 2, 0), ('stop', 2, 4)]
```
(`collected` 4: kuch hamare objects, aur kuch uske instance `__dict__`s; ye naye versions me alag ho sakta hai.)

**Roadmap ki chetavani (design badal raha hai):** CPython ke GC me naye versions me kaafi experiments hue hain (incremental/young-old generations, thresholds ke changes, aur free-threaded build jisme GC alag chalta hai). Isliye "3 generations aur 700 threshold" wali purani jaankari ab sab versions par sahi nahi hai. Concept (refcount + cycle collector) wahi hai; **numbers aur algorithm ka detail apne version ke `gc` docs / What's New me dekho.**

**Common mistake / gotcha:** (1) "GC band kar do to speed badhegi": `gc.disable()` kuch workloads me chalta hai (jaise short batch scripts jinme cycles nahi), par cycles banne par memory leak hoga. (2) Ye sochna ki **sab** memory GC se free hoti hai: zyada tar memory refcount se hi free hoti hai; GC sirf cycles ke liye hai.

---

### 2.5 Memory leaks aur `tracemalloc` se debugging

Python me "leak" ka matlab aksar ye hota hai ki **kuch ne object ko strong reference se pakad rakha hai** (C-extension leak alag baat hai). Common karan:
- **Global/class-level list/dict** jo sirf badhti hai (cache bina limit ke, "debug ke liye" list).
- **Unbounded `lru_cache(maxsize=None)`**, ya `dict` cache jisme kabhi evict nahi.
- **Callbacks/listeners** jo register ho kar kabhi unregister nahi hote.
- **Exception/traceback** ko store karna (frames + locals zinda).
- **Closures** jo bade object capture karte hain (Day 6 ke cells).
- Cycles jo `gc.disable()` ya `__del__` jaisi galtiyon se free nahi hote.

**Tareeqa:** `tracemalloc.take_snapshot()` do points par lo aur `compare_to` se dekho kaun si line ki memory badhi:
```python
import gc, tracemalloc

_seen_requests = []                      # BUG: global list, kabhi saaf nahi hoti

class Request:
    def __init__(self, i):
        self.i = i
        self.payload = bytearray(1000)   # ~1 KB

def handle(i):
    req = Request(i)
    _seen_requests.append(req)           # "debug ke liye" rakha aur bhool gaye

tracemalloc.start()
for i in range(500): handle(i)
snap1 = tracemalloc.take_snapshot()
for i in range(500, 1500): handle(i)
snap2 = tracemalloc.take_snapshot()
for stat in snap2.compare_to(snap1, "lineno")[:2]:
    print(stat)
print([type(x).__name__ for x in gc.get_referrers(_seen_requests[0])])
```
```
...leak_hunt.py:10: size=1548 KiB (+1032 KiB), count=3000 (+2000), average=528 B
...leak_hunt.py:14: size=132 KiB (+85.9 KiB), count=1500 (+1000), average=90 B
['dict', 'list']
```
- `compare_to(...)` batata hai: snapshots ke beech 1000 aur requests me line 10 (`bytearray(1000)`) se **+1032 KiB** (~1 KB har request) badhe, aur koi object free nahi hua. Memory sirf badhti hai = leak, aur ye bhi ki kaun si line ne allocate kiya.
- `gc.get_referrers(obj)` batata hai **kaun is object ko pakde hai** (`list` = `_seen_requests`, `dict` = request ka `__dict__`/module namespace): "kis ne pakad rakha" ka jawab.
- Fix: list hata do (ya bounded `collections.deque(maxlen=...)`), ya weak reference.

**Common mistake / gotcha:** `tracemalloc` sirf Python allocations dekhta hai; C extensions (numpy ke buffers, kuch libraries) ya OS-level memory alag napni padti hai. Aur `tracemalloc` dheema hai, sirf debugging me.

---

## 3. Hands-on

Roadmap task: **refcount track karo; cycle banao, GC on/off karke dekho; `weakref` cache banao; leak pakdo.** Hook: patient record cache jo memory leak karta hai, `weakref` se fix.

### Part A: refcount track karo
**Pehle khud try karo:** `day12/refcount_demo.py`: `Rec` class (`__del__` print kare). Ek object ko naam, list, dict me daal ke har step par `sys.getrefcount` print karo (**sirf badlaav** dekho), phir `del`, rebind aur function scope se free hone ka `__del__` print dekho.

<details>
<summary>Solution (`day12/refcount_demo.py`, verified)</summary>

```python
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
```
Output (3.14.6; function ke andar absolute numbers ek kam: 1, 2, 3, 2, 1 jabki module-level par 2, 3, 4, 3, 2 aate):
```
naam r: 1
list me daala: 2
dict me daala: 3
list hatai: 2
dict saaf: 1
del r ke baad alias zinda: A
del alias ->
  __del__ A
rebind:
  __del__ B
x ab C hai: C
  __del__ C
function scope:
  scope ke andar
  __del__ D
scope khatam hua
```
Har holder par **+1**, har hatne par **-1**: wahi dekhna tha. `__del__` ki jagah dekho: har baar refcount 0 hone ki **usi line** par chala.
</details>

### Part B: cycle banao, GC on/off karke dekho
**Pehle khud try karo:** `day12/cycle_gc.py`: do `Node` ka cycle banao, `gc.disable()` ke saath `del` karke dikhao ki object zinda hai (`weakref` se check), phir `gc.collect()` se free karo. `gc.get_threshold()`, `get_count()`, `get_stats()` print karo.

<details>
<summary>Solution (`day12/cycle_gc.py`, verified)</summary>

```python
import gc
import sys
import weakref
from typing import Any


class Node:
    def __init__(self, name: str) -> None:
        self.name = name
        self.other: Node | None = None

    def __del__(self) -> None:
        print(f"  __del__ {self.name}")


def cycle_demo() -> None:
    gc.collect()  # pehle ka kachra saaf, taaki neeche ka count sirf hamare cycle ka ho
    gc.disable()  # automatic GC band, taaki refcount ki limit saaf dikhe
    try:
        n1, n2 = Node("n1"), Node("n2")
        n1.other, n2.other = n2, n1  # cycle: n1 -> n2 -> n1
        probe = weakref.ref(n1)  # weakref refcount nahi badhata
        print("refcount n1:", sys.getrefcount(n1), "(naam + n2.other + argument; function ke andar 3.14 me ek kam dikh sakta hai)")
        del n1, n2
        print("del ke baad zinda?", probe() is not None, "<- refcount 0 nahi hua, cycle ki wajah se")
        found = gc.collect()
        print("gc.collect() ne mile unreachable objects:", found, "| zinda?", probe() is not None)
    finally:
        gc.enable()


def gc_info() -> None:
    print("threshold:", gc.get_threshold(), "| count:", gc.get_count(), "| enabled:", gc.isenabled())
    stats: list[dict[str, Any]] = gc.get_stats()
    for gen, s in enumerate(stats):
        print(f"  gen{gen}: {s}")
    print("tracked? []:", gc.is_tracked([]), "| 1:", gc.is_tracked(1), "| 'abc':", gc.is_tracked("abc"),
          "| (1, 2):", gc.is_tracked((1, 2)), "| (1, []):", gc.is_tracked((1, [])))


if __name__ == "__main__":
    cycle_demo()
    gc_info()
```
Output (3.14.6):
```
refcount n1: 2 (naam + n2.other + argument; function ke andar 3.14 me ek kam dikh sakta hai)
del ke baad zinda? True <- refcount 0 nahi hua, cycle ki wajah se
  __del__ n1
  __del__ n2
gc.collect() ne mile unreachable objects: 2 | zinda? False
threshold: (2000, 10, 10) | count: (2, 0, 0) | enabled: True
  gen0: {'collections': 4, 'collected': 59, 'uncollectable': 0}
  gen1: {'collections': 0, 'collected': 0, 'uncollectable': 0}
  gen2: {'collections': 1, 'collected': 81, 'uncollectable': 0}
tracked? []: True | 1: False | 'abc': False | (1, 2): False | (1, []): True
```
`stats` ke counts (collections/collected) us process ke start se ab tak ke hain, to har run me thode alag. `del` ke baad object **zinda** raha (refcount cycle ki wajah se 0 nahi hua), `gc.collect()` ne dono free kiye, aur `__del__` chale (3.4+ me cycle ke `__del__` wale objects bhi free hote hain).
</details>

### Part C: Patient record cache jo leak karta hai, `weakref` se fix
**Pehle khud try karo:** `day12/patient_cache.py`:
1. `PatientRecord(mrn)` (200 synthetic notes ka payload).
2. `LeakyCache.get(mrn)`: dict me strong reference rakhe, kabhi hataye nahi.
3. `WeakCache.get(mrn)`: `weakref.WeakValueDictionary` use kare.
4. 2000 alag patients ke requests chalao (har request record leke chhod de), `tracemalloc` se dono ka memory napo.
5. Soch ke batao: `WeakCache` ek **sahi cache** hai ya nahi? Agar nahi to kya use karte?

<details>
<summary>Solution (`day12/patient_cache.py`, verified)</summary>

```python
import tracemalloc
import weakref
from collections.abc import Callable
from functools import lru_cache


class PatientRecord:
    def __init__(self, mrn: str) -> None:
        self.mrn = mrn
        self.notes = [f"synthetic note {i} for {mrn}" for i in range(200)]  # kuch KB ka payload


class LeakyCache:
    """Strong reference: entry kabhi nahi hatti."""

    def __init__(self) -> None:
        self._data: dict[str, PatientRecord] = {}

    def get(self, mrn: str) -> PatientRecord:
        if mrn not in self._data:
            self._data[mrn] = PatientRecord(mrn)
        return self._data[mrn]


class WeakCache:
    """Weak reference: record tabhi tak jab tak koi aur use pakde hai."""

    def __init__(self) -> None:
        self._data: weakref.WeakValueDictionary[str, PatientRecord] = weakref.WeakValueDictionary()

    def get(self, mrn: str) -> PatientRecord:
        rec = self._data.get(mrn)
        if rec is None:
            rec = PatientRecord(mrn)
            self._data[mrn] = rec
        return rec

    def __len__(self) -> int:
        return len(self._data)


def handle_requests(get: Callable[[str], PatientRecord], n: int) -> None:
    for i in range(n):
        rec = get(f"SYN-{i:05d}")  # har request alag patient
        _ = len(rec.notes)  # kuch kaam, phir rec chhoot jaata hai


def measure(label: str, get: Callable[[str], PatientRecord], n: int = 2000) -> None:
    tracemalloc.start()
    handle_requests(get, n)
    current, _peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label:22} {current / 1e6:7.2f} MB baad me")


if __name__ == "__main__":
    leaky, weak = LeakyCache(), WeakCache()
    measure("LeakyCache (strong)", leaky.get)
    measure("WeakCache (weakref)", weak.get)
    print("WeakCache me entries bachi:", len(weak))

    # identity map: jab tak koi record pakde hai, dobara wahi object milta hai
    held = weak.get("SYN-00001")
    print("same object milta hai:", weak.get("SYN-00001") is held, "| entries:", len(weak))

    # bounded cache chahiye to LRU (cache ka size limit ke saath)
    @lru_cache(maxsize=100)
    def lru_get(mrn: str) -> PatientRecord:
        return PatientRecord(mrn)

    measure("lru_cache(maxsize=100)", lru_get)
```
Output (3.14.6):
```
LeakyCache (strong)      32.62 MB baad me
WeakCache (weakref)       0.00 MB baad me
WeakCache me entries bachi: 0
same object milta hai: True | entries: 1
lru_cache(maxsize=100)    1.64 MB baad me
```
**Kya dikha:**
- `LeakyCache` 2000 records ke baad **32.6 MB** pakde hai aur har naye patient ke saath badhta rahega: unbounded growth = leak.
- `WeakCache` **0 MB**: record ka koi aur strong holder nahi bacha (request khatam), isliye `WeakValueDictionary` ne entry hata di.
- **Par ye cache nahi hai!** Weak cache me sab "hit" miss ho jaate hain jab koi record pakde na ho: jo cheez kisi ne nahi pakdi wo turant gayab, to "pehle load kiya hua record dobara use karo" ka fayda nahi milta. Iska sahi use **identity map** hai: jab tak koi code ek patient ka record pakde hai, dobara maangne par **wahi object** (`weak.get(...) is held` → `True`), taaki do jagah alag copies me edit na ho (Day 10 wala bug).
- Asli cache ke liye **bounded** policy chahiye: `lru_cache(maxsize=100)` ne max 100 records (~1.6 MB) rakhe, baaki evict. Jaisi zaroorat ho (TTL, size limit) waisa cache; weakref sirf tab jab "zinda rehne tak" semantics chahiye.
</details>

### Part D: Leak pakdo
**Pehle khud try karo:** `day12/leak_hunt.py` me deliberately leaky handler (global list) likho, `tracemalloc` snapshots ka `compare_to` chalao aur `gc.get_referrers` se batao kaun pakde hai.

<details>
<summary>Solution (`day12/leak_hunt.py`, verified)</summary>

Code section 2.5 me hai (wahi file). Output (3.14.6):
```
snapshot compare (sabse zyada badhne wali lines):
  ...leak_hunt.py:10: size=1548 KiB (+1032 KiB), count=3000 (+2000), average=528 B
  ...leak_hunt.py:14: size=132 KiB (+85.9 KiB), count=1500 (+1000), average=90 B
kaun pakde hai? referrers: ['dict', 'list']
```
Line 10 (`bytearray(1000)`) sabse zyada badhi, line 14 (`Request(i)`) dusri; `referrers` me `list` (global `_seen_requests`) dikhi. Fix: wo list hatao, ya `collections.deque(maxlen=100)` jaisi bounded cheez rakho.
</details>

### Extra Practice 1 (Easy)
Bina chalaye batao `__del__` kab chalega:
```python
a = Rec("X"); b = a; c = [a]
del a; del b
print("A")
c.clear()
print("B")
```

<details>
<summary>Solution</summary>

`A` print hota hai, phir `c.clear()` par `__del__ X`, phir `B`:
```
A
  __del__ X
B
```
`del a`, `del b` sirf do naam hatate hain; list `c` abhi bhi object ko pakde hai. `c.clear()` ke saath refcount 0 hua aur turant `__del__`.
</details>

### Extra Practice 2 (Medium)
`weakref.finalize` se ek object ke free hone par message print karo, aur check karo ki `fin.alive` pehle `True` aur object ke `del` ke baad `False` hota hai. Dikhao ki ek `list` ke liye `weakref.ref` kyun fail hoti hai, aur `list` ka subclass kaise chalta hai.

<details>
<summary>Solution</summary>

```python
import weakref

class Patient:
    def __init__(self, mrn): self.mrn = mrn

t = Patient("T")
fin = weakref.finalize(t, print, "  finalize ran for T")
print(fin.alive)          # True
del t                     # finalize ran for T
print(fin.alive)          # False

try:
    weakref.ref([])
except TypeError as e:
    print(e)              # cannot create weak reference to 'list' object

class L(list): pass
print(weakref.ref(L()) is not None)     # True  (subclass me __weakref__ slot aa jaata hai)
```
`list`/`dict`/`int`/`str` jaise built-in types `__weakref__` slot nahi rakhte (memory bachane ke liye), is liye seedha weakref nahi; apna subclass ya aam class instance ho to chalta hai.
</details>

---

## 4. AI Connection

**1. Agent/chat state aur cache leak.** Ek chat service me `sessions = {}` jisme har user ki history strong reference se rakhi jaati hai aur kabhi hati nahi: har naya user memory badhata hai (upar ka `LeakyCache`). Fix: size-bounded cache (LRU/TTL), ya session ko expire karo. Healthcare me patient records ke liye ye PHI-retention ka bhi sawal hai (kitni der memory me).

**2. `lru_cache` on LLM-related functions.** Embeddings/LLM responses ko `@lru_cache(maxsize=None)` se cache karna asaan hai, par unbounded cache leak ban jaata hai. `maxsize=` zaroor do (Day 6 ke decorator ka real use).

**3. Callbacks/event listeners.** Streaming (token callbacks) ya agent hooks me function register hote hain; agar register karne wale object ko free karna ho to `WeakMethod`/unregister chahiye, warna listener ke saath uska poora object zinda rehta hai.

**4. Debugging playbook.** Service ki memory badh rahi hai → `tracemalloc` snapshots compare → `gc.get_referrers` se kaun pakde hai → fix. Ye wahi workflow hai jo Day 15 (profiling) me aur aage use hoga. (Ye sab maine mock/synthetic data par dikhaya; asli LLM SDK Phase 8 me.)

---

## 5. Interview Questions

**Q1. Reference counting aur garbage collector me kya farak hai? Cycle kab GC ke bina nahi marti?**

<details>
<summary>Answer</summary>

CPython me har object ka refcount hota hai; 0 hote hi object turant free hota hai (deterministic, isse zyada tar memory free hoti hai). Ye cycles ko nahi pakad sakta: A↔B ek dusre ko point karte hain to dono ka count kabhi 0 nahi hota. Cycle ke liye generational GC (`gc` module) container objects ke graph me unreachable cycles dhoondhta hai aur free karta hai. Cycle ko GC ke bina free karne ka tareeqa nahi: `gc.disable()` ke baad cycle wale objects tab tak zinda rehte hain jab tak `gc.collect()` na chale. (Weakref se cycle todi ja sakti hai.)
</details>

**Q2. `del x` kya karta hai? `__del__` par cleanup ke liye bharosa kyun nahi karna chahiye?**

<details>
<summary>Answer</summary>

`del x` naam hataata hai aur object ka refcount ek kam karta hai; object tabhi free hota hai jab refcount 0 ho. `__del__` finalizer hai jo free hone se pehle chalta hai, par language usse guarantee nahi karti (PyPy me alag), cycle me chalne ka timing GC par tikta hai, interpreter exit par order/timing pakka nahi, aur usme exception ignore ho jaati hai. Cleanup ke liye `with`/context manager, `try/finally`, ya `weakref.finalize` use karo.
</details>

**Q3. `weakref` kya hai aur kab use karte ho? Kaun se objects par nahi lagta?**

<details>
<summary>Answer</summary>

Weak reference object ko point karta hai bina refcount badhaye, to object ko zinda nahi rakhta; free hone par `ref()` `None` deta hai. Use: caches/registries jahan entry tabhi tak chahiye jab tak object kahin aur use ho raha hai (identity map, `WeakValueDictionary`), observer/callback patterns me leak se bachne ke liye, aur cycles todne ke liye. `list`, `dict`, `int`, `str`, `tuple` jaise built-ins par seedha nahi lagta (unka subclass ya normal class instance chalta hai; `__slots__` me `__weakref__` slot chahiye). Weak cache kabhi bhi normal cache ka replacement nahi: bounded LRU/TTL alag cheez hai.
</details>

---

**Agla step:** `day12/` ko `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 13 start karo"**.
