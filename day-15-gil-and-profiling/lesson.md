# Day 15: GIL, Profiling + Phase 2 Revision

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 2, Day 15
>
> **Verified on:** Windows, CPython 3.14.6 (**normal build, GIL enabled**), uv 0.11.29, mypy 2.4.1. Saare examples chalaye hain; outputs asli hain.
> **Free-threaded build (GIL-free) maine install nahi kiya**, isliye us hisse ka kuch bhi yahan "verified" nahi hai (2.1 me saaf likha hai).
> **Timing ka dhyan:** Ye benchmark ek laptop par chale (**4 physical core / 8 logical**, power-limited). Numbers har run me badalte hain; maine jahan fark dikha wahan range di hai. **Trend** (kaun kab jeetta hai) seekho, exact number nahi.
> **Code files:** `day15/gil_benchmark.py`, `day15/race_demo.py`, `day15/profile_demo.py`, `day15/phase2_checks.py` (type hints ke saath, `mypy --strict` pass).

---

## 1. Aaj kya seekhenge aur kyun

Aaj Phase 2 ka last din hai. Hum seekhenge: **GIL** (kya hai, kyun hai, CPU-bound vs IO-bound par asar, free-threaded build ka idea), **profiling** (`cProfile`, `timeit`: pehle naapo, phir optimize karo), aur **Phase 2 (Day 9-15) ka revision**.

**Kyun:** LLM apps ka zyada tar kaam IO-bound hota hai (API ka wait), par parsing/chunking CPU-bound. Galat tool chunne par (CPU kaam par threads) kuch tez nahi hota, aur galat jagah optimize karne par (jaha time ja hi nahi raha) mehnat barbaad. Aaj ka benchmark dikhata hai ki 8 FakeLLM calls threads se **~6-8x** tez hui, jabki CPU kaam par threads se **koi fayda nahi** (balki thoda dheema).

---

## 2. Theory

### 2.1 GIL: kya hai, kyun hai

**Concept:** **GIL (Global Interpreter Lock)** CPython ka ek lock hai: ek interpreter me **ek time par sirf ek thread** Python bytecode chala sakta hai. Teen threads ho to bhi baari-baari se chalte hain.

Analogy: ek rasoi me ek hi **chaabi** (key) hai jo ek time par ek hi cook ke paas ho sakti hai. Jab ek cook sabzi ke ubalne ka **intezaar** kar raha ho (IO wait), wo chaabi doosre ko de deta hai. Par agar sab cooks ko **lagatar kaat-chhaant** (CPU kaam) karni ho, to chaabi ek ke paas hone se sab ek-ek karke hi kaam karenge: 4 cooks hone ka koi fayda nahi.

**Kyun hai?** CPython memory **refcount** se manage karta hai (Day 12): har object ka `ob_refcnt`, jo har assignment par badhta/ghatta hai. Agar do threads ek saath refcount badhayen/ghatayen aur koi lock na ho, to count galat ho sakta hai (object jaldi free ya kabhi free nahi). Har refcount operation par alag lock lagana bahut dheema hota. Ek **bada global lock** simple hai, single-thread code ko tez rakhta hai, aur C extensions likhna aasan karta hai. Iska kharcha: multi-core par pure-Python CPU kaam threads se parallel nahi hota.

**JS/PHP comparison:**
- **Node.js** me JavaScript ek hi thread par chalta hai (event loop); parallel kaam ke liye `worker_threads` ya processes. Python me threads **asli OS threads** hain, par GIL ki wajah se bytecode serial chalta hai.
- **PHP** (FPM) me har request alag process me jaati hai, threads se kaam kam hota hai: isliye "processes se parallelism" ka model tumhare liye naya nahi.

**Kab GIL chhoda jaata hai?**
1. **Blocking IO ke waqt** (`time.sleep`, socket/network, file read): thread wait karte waqt GIL chhod deta hai.
2. **C extensions jo jaan-boojh ke chhodte hain** (`hashlib` bade buffer par, NumPy ke bahut operations, `zlib`...).
3. **Periodically:** agar ek thread lagatar chalta rahe to bhi doosre thread ko mauka dene ke liye GIL "switch interval" par chhoda jaata hai. `sys.getswitchinterval()` → **`0.005`** (5 millisecond; mere 3.14.6 par dekha).

**GIL ye nahi karta:** tumhare **logic ko thread-safe** nahi banata. Wo sirf interpreter ke andar ke data structures (refcount, dict ke andar ke operations) ko bachata hai. Ek "read, kuch kaam, write" jo multi-step ho, beech me thread switch hone par kho sakta hai. Maine `day15/race_demo.py` me ye reproduce kiya (4 threads x 1,00,000 baar `counter += 1` jaisa read-modify-write, expected 4,00,000):
```
expected: 400000
beech me kuch nahi        : 400000
beech me function call    : 315086
beech me time.sleep(0)    : 100000
switch interval 1e-6 + call: 138611
Lock ke saath (sleep(0))  : 400000
```
- **Seedha `read; write`** (beech me kuch nahi) hamare run me kharab **nahi** hua: GIL switch ke mauke limited hote hain, isliye race "rarely" hoti hai. Ye safe hone ka saboot nahi: ye sirf yahan reproduce nahi hua.
- **Beech me ek function call** (ek jagah jahan switch ho sakta hai) aate hi updates kho gaye (3,15,086 / 4,00,000). `time.sleep(0)` ne thread ko zabardasti chhodne par aur bhi bura (1,00,000).
- **`threading.Lock` ke saath** hamesha sahi (4,00,000). Matlab: **GIL hone par bhi shared state par Lock chahiye.**

**Under the hood:** GIL ek mutex + condition jaisa structure hai. Jo thread GIL maangta hai wo (switch interval ke baad) "gil_drop_request" flag set karta hai; chalta hua thread agli **eval breaker** check par (interpreter loop me jagah jagah, jaise function call aur loop ke peeche jump) GIL chhod deta hai. Isliye switch **kuch khaas jagahon par** hota hai, har bytecode ke beech nahi (Day 9 ka `dis` dekho: `c.n += 1` ka `LOAD_ATTR → BINARY_OP → STORE_ATTR` ek baar me, hamare run me, nahi toota). *(Ye switch ki jagahon ka explanation mere data (race demo ke nateeje) aur meri jaankari par based hai; C source maine nahi padha.)*

#### CPU-bound vs IO-bound: maine naapa

`day15/gil_benchmark.py`: wahi kaam 4 (CPU) ya 8 (IO) baar: **sequential vs `ThreadPoolExecutor` vs `ProcessPoolExecutor`** (+ `asyncio.gather` ka preview, Day 31). Last run:
```
Python 3.14.6 | GIL enabled: True | CPUs: 8 | switch interval: 0.005s
khaali kaam par 4 processes ka pool: 0.91s (sirf startup + shutdown)
CPU-bound (pure Python loop) x4
  sequential  9.26s | threads 10.92s (0.85x) | processes  5.86s (1.58x)
IO-bound (FakeLLM, 0.5s wait) x8
  sequential  4.14s | threads  0.67s (6.14x) | processes  3.85s (1.08x)
  asyncio.gather x8: 0.51s
C-extension (sha256 of 50MB) x4
  sequential  0.32s | threads  0.12s (2.63x)
```
Alag-alag runs me jo range dikhi: CPU-bound **threads 0.84x-0.97x** (kabhi fayda nahi, thoda nuksan), **processes 1.3x-1.9x**; IO-bound **threads 6.1x-7.9x**; sha256 **threads 2.6x-3.2x**.

Kya matlab:
- **CPU-bound + threads = fayda nahi (0.85x, thoda dheema):** 4 threads GIL ke liye ladte rahe, switching ka overhead alag. Yahi GIL hai.
- **CPU-bound + processes = fayda, par 4x nahi:** har process ka **apna interpreter aur apna GIL**, isliye sach me parallel. Par (1) process shuru karna mehenga hai: Windows par `spawn` (naya interpreter, imports dobara): khaali pool ka startup hi **0.9-1.4 s**; Linux par `fork` sasta hota hai. (2) mere laptop me 4 physical core (8 logical) hain aur power-limited hai; 4 parallel processes me har ek akele chalne se dheema chala (kaaran maine verify nahi kiya). Isliye ~1.6-1.9x mila, ideal 4x nahi.
- **IO-bound + threads: ~6-8x:** 8 calls ka 0.5s wait ek saath hua, wait ke waqt GIL chhoda gaya. `asyncio` ne bhi wahi (0.51s) kiya, bina threads ke (Day 31).
- **IO-bound + processes: bekaar (~1.1x):** startup ka kharcha hi 3-4 s kha gaya, wait to threads se bhi chhup jaata.
- **C-extension (`hashlib`) + threads: ~2.6-3.2x:** `hashlib` bade buffer par GIL chhodta hai, isliye pure-C kaam threads par parallel hua. Isiliye NumPy jaise libraries multi-thread me tez ho sakti hain.

**Thumb rule:**

| Kaam | Kya chunein |
|---|---|
| IO-bound (LLM/API call, DB, file read) | `asyncio` ya threads |
| CPU-bound pure Python (parsing, chunking, regex) | processes (`ProcessPoolExecutor`) |
| CPU-bound par C-extension me (NumPy, hashlib) | threads bhi chal sakte hain (library GIL chhodti hai) |
| Bahut chhota kaam | pehle khud sequential, parallelism ka overhead bhi hota hai |

**Free-threaded build (3.13+): kya hai (verified nahi):** CPython 3.13 se ek **optional build** aata hai jisme **GIL nahi hota** (PEP 703): `python3.13t`/`3.14t` jaisa naam. Wahan threads asli parallel chal sakte hain. Meri jaankari hisaab se: 3.13 me ye experimental tha aur 3.14 me iske support ka darja badha, par ye abhi default nahi hai; kuch C extensions ko is build ke liye update chahiye hote hain, aur single-thread speed me kuch kharcha ho sakta hai. **Ye saari baatein maine verify nahi kari:** mere paas sirf normal build hai (`sys._is_gil_enabled()` → `True`, `sysconfig.get_config_var("Py_GIL_DISABLED")` → `0`). Khud try karna ho to: `uv python install 3.14t` phir `uv run --python 3.14t day15/gil_benchmark.py` (wahan `sys._is_gil_enabled()` `False` aana chahiye). Support aur performance ke liye **apne version ka official docs** dekho; ye cheez tezi se badal rahi hai.

**Common mistake / gotcha:**
1. **CPU kaam par threads lagana** ("threads se tez hoga"): hota nahi (upar 0.85x).
2. **"GIL hai to Lock ki zaroorat nahi":** race demo me dekha, galat.
3. **Windows par `if __name__ == "__main__":` bhoolna** `multiprocessing`/`ProcessPoolExecutor` me: worker processes script ko dobara import karte hain, bina guard ke wo bhi pool bana ke recursion me padte hain (Day 7). Aur module ke **top-level par bhaari kaam** (jaise 50 MB `os.urandom`) har worker me dobara chalta hai, isliye maine use `main` ke andar rakha.
4. **Processes ko lambda/local function dena:** pickle nahi hota; function module-level hona chahiye (benchmark me `call(fn)` wahi karta hai).
5. **Processes ke beech state share nahi hoti:** har process apni copy chalata hai (Day 10 ke aliasing wali baat yahan ulti ho jaati hai: argument aur result **copy** (pickle) hokar aate-jaate hain).
6. Threads ki exception **thread me hi** reh jaati hai; `future.result()` se bahar aati hai (Extra Practice 2 me hai).

---

### 2.2 Profiling: `cProfile` aur `timeit`

**Concept:** **Pehle naapo, phir optimize karo.** "Ye line slow lag rahi hai" aksar galat hota hai. Do tools:
- **`cProfile`** (stdlib): poora program kis **function** me kitna time kharch karta hai. Jaanne ke liye "kaunsa hissa slow hai".
- **`timeit`** (stdlib): ek chhote code ke tukde ko baar baar chalake **sahi tarah time** naapta hai. Jaanne ke liye "ye version us se tez hai kya".

**JS/PHP comparison:** JS me `console.time` aur Chrome DevTools Profiler; PHP me Xdebug/Blackfire. Python me ye stdlib me hi hai.

**`cProfile` ka output padhna.** `day15/profile_demo.py` me ek chhota pipeline hai: 20 synthetic notes, har ek pe `redact` (regex) → `slow_unique_words` (naive, list membership) → `fake_llm_call` (0.01 s ka sleep, network wait ka stand-in):
```python
import cProfile, pstats, io

pr = cProfile.Profile()
pr.enable()
pipeline(notes)
pr.disable()
out = io.StringIO()
pstats.Stats(pr, stream=out).strip_dirs().sort_stats("cumulative").print_stats(6)
print(out.getvalue())
```
```
         8242 function calls in 0.237 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.237    0.237 profile_demo.py:34(pipeline)
       20    0.000    0.000    0.205    0.010 profile_demo.py:13(fake_llm_call)
       20    0.205    0.010    0.205    0.010 {built-in method time.sleep}
       20    0.027    0.001    0.029    0.001 profile_demo.py:22(slow_unique_words)
       20    0.000    0.000    0.002    0.000 profile_demo.py:18(redact)
       20    0.002    0.000    0.002    0.000 {method 'sub' of 're.Pattern' objects}
```
Columns:
- **`ncalls`**: kitni baar bulaya gaya.
- **`tottime`**: us function ka **apna** time (uske andar bulaye gaye functions ko chhodkar).
- **`cumtime`**: **kul** time (andar ke calls samet).
- `percall`: time / calls.

Kya nikala:
- Kul **0.237 s**. Usme se **0.205 s (~86%)** `time.sleep` me: network/LLM wait. Is pipeline ko tez karne ka sabse bada raasta **wait ko overlap karna** hai (threads/asyncio), na ki Python code ko tune karna.
- CPU ka hissa dekhein to **`slow_unique_words`** sabse upar (0.027 s apna time), `redact` (regex) sirf 0.002 s. Yaani agar CPU kaam optimize karna ho to pehla shikaar yahi.
- CLI se bhi: `python -m cProfile -s tottime script.py` (sort: `tottime`, `cumulative`, `ncalls`).

**Fix aur `timeit` se confirm** (Day 13: `x in list` O(n), dict hash table):
```python
import timeit

def fast_unique_words(note):
    return list(dict.fromkeys(note.split()))      # hash table + order bachta hai

slow = min(timeit.repeat(lambda: slow_unique_words(notes[0]), number=20, repeat=5))
fast = min(timeit.repeat(lambda: fast_unique_words(notes[0]), number=20, repeat=5))
print(f"slow {slow:.4f}s | fast {fast:.4f}s | speedup {slow / fast:.1f}x")
# slow 0.0210s | fast 0.0010s | speedup 21.8x
```
**~22x tez.** (Aur pehle `assert slow_unique_words(...) == fast_unique_words(...)` se result barabar hone ka check kiya: optimize karte waqt galat na ho.) Par **poore pipeline** par asar chhota rahega: 0.027 s 0.001 s ban gaya, par 0.205 s ka wait wahi hai. Ye **Amdahl's law** ka asar hai: jo hissa kul time ka chhota hai usse tez karne ka fayda bhi chhota. Isiliye pehle profile, phir decide.

CLI se `timeit` (maine chalaya): `500 in list` vs `500 in set`:
```
$ python -m timeit -s "x=list(range(1000))" "500 in x"
50000 loops, best of 5: 8.3 usec per loop
$ python -m timeit -s "x=set(range(1000))" "500 in x"
5000000 loops, best of 5: 73.5 nsec per loop
```
Set ~100x tez (Day 13 ka O(n) vs O(1)).

**Under the hood:** `cProfile` C me likha **deterministic profiler** hai: har function call aur return par hook lagata hai aur time note karta hai. Isliye **overhead** hai, aur function-calls zyada ho to bahut. Maine ek aise code par naapa jisme 15 lakh chhote function calls the (generator ke): normal **0.35 s**, `cProfile` ke saath **1.03 s** (**~3x**). Isliye cProfile ke absolute numbers ko "asli speed" mat samjho; **kaun sa function zyada time leta hai** (relative) wahi dekho. `timeit` alag hai: ye profiler nahi, sirf loop me chalata hai aur garbage collector ko default me band rakhta hai (taaki timing noise kam ho).

**`timeit` me `min` kyun?** Noise (OS, doosre process) hamesha time **badhata** hai, kabhi ghatata nahi, isliye sabse chhoti reading asli kaam ke sabse kareeb hai. (Isi liye `timeit.repeat` ka `min` lete hain, average nahi.)

**Common mistake / gotcha:**
1. **Bina naape optimize karna** (galat jagah mehnat).
2. **`cProfile` ke time ko asli time maanna** (3x inflated).
3. **`timeit` me setup ko bhi naapna** (setup `-s` me ya lambda ke bahar rakho), aur **bahut chhote `number`** se.
4. **Sirf micro-benchmark par bharosa:** asli program me cache/IO/data size alag hota hai; end-to-end naapo.
5. **Wall time vs CPU time:** `time.perf_counter()` wall-clock hai (IO wait samet); CPU ka asli time `time.process_time()` se. LLM apps me wall time zyada, CPU kam hota hai.
6. Aur tools bhi hain (line-by-line profilers, sampling profilers jaise py-spy/scalene, `line_profiler`) par ye **third-party** hain, maine yahan install nahi kiye, isliye unka output "not verified"; unke naam aur API badalte rehte hain, current docs dekho. Memory ke liye `tracemalloc` (Day 11-12).

---

### 2.3 Phase 2 ka revision (Day 9 to 15)

| Day | Topic | Ek line me yaad rakho |
|---|---|---|
| 9 | CPython architecture + bytecode | source → tokens → AST → bytecode → PVM; `dis`; `.pyc`; local variable `LOAD_FAST` |
| 10 | Everything is an object | variable = naam, object alag; `is` vs `==`; mutable/shallow/deep copy; pass by object reference |
| 11 | Memory & interning | har object ka overhead; small int cache `[-5, 256]`; string interning; `pymalloc`; `tracemalloc` |
| 12 | Refcount + GC | refcount 0 par turant free; cycle ke liye generational GC; `weakref`; leak = strong reference |
| 13 | List/dict/set internals | list = pointer array (amortized O(1) append); dict = compact hash table; hashable = immutable + hash/eq contract |
| 14 | Frames, iterators, generators | call = frame; iterator protocol; generator = suspended frame (lazy, memory flat) |
| 15 | GIL + profiling | ek time par ek thread bytecode; IO → threads/async, CPU → processes; pehle naapo |

**Runnable revision:** `day15/phase2_checks.py` me Phase 2 ke har din ke ek-ek fact ka `assert` check hai:
```
ok   check_day9_bytecode
ok   check_day10_names_and_objects
ok   check_day11_memory
ok   check_day12_refcount_and_gc
ok   check_day13_containers
ok   check_day14_generators
ok   check_day15_gil
Phase 2 ke saare checks pass
```
Koi fact kisi aur Python version par tootega to `AssertionError` batayega (jaise small-int cache range ya list ka growth formula, jo version-specific hain).

**Phase 2 evaluation (Phase 3 shuru karne se pehle khud jawab do, phir dekho):**

<details>
<summary>1. Python code ka source se output tak ka pipeline batao (tokens, AST, bytecode, PVM).</summary>

Source → **tokenizer** (tokens) → **parser** (AST; syntax error yahin) → **compiler** (bytecode, code object) → **PVM** (eval loop bytecode ko ek-ek chalata hai, stack-based). Import hone wale modules ka bytecode `__pycache__/*.pyc` me cache hota hai (startup tez, execution wahi). Hot code ko 3.11+ ka adaptive interpreter specialize karta hai. (Day 9)
</details>

<details>
<summary>2. `a = b` ke baad `a is b` kyun True hota hai? Aliasing bug ka ek example do.</summary>

Assignment binding hai: `a = b` naya object nahi banata, `a` naam ko usi object se bind kar deta hai jis se `b` bind hai (`id` same). Mutable object me ek naam se badlaav doosre se dikhta hai. Example: `enc2 = enc1.copy()` (shallow) me nested `allergies` list shared rehti hai, ek encounter ka edit doosre me dikhta hai; fix `copy.deepcopy`. (Day 10)
</details>

<details>
<summary>3. `x = 256; y = 256; x is y` aur `x = 257` wale case me farak kyun?</summary>

CPython `-5..256` ki ints pehle se cache karta hai, isliye runtime par bani in values ke liye `is` `True`; iske bahar har baar naya object. Par ek hi code block me same constant (`257`) compiler merge kar deta hai, isliye wahan `True` bhi aa sakta hai. Ye implementation detail hai, `==` use karo. (Day 11; `day15/phase2_checks.py` me `make_int` se dono verify)
</details>

<details>
<summary>4. Refcount aur GC me kya farak? Cycle kab GC ke bina nahi marti?</summary>

Refcount: har object ka count, 0 hote hi turant free (deterministic), zyada tar memory isi se free. Par A↔B jaise cycle me count kabhi 0 nahi hota, isliye generational cycle-GC (`gc` module) container objects ke graph me unreachable cycles dhoondh ke free karta hai. `gc.disable()` ke baad cycle tab tak zinda rehti hai jab tak `gc.collect()` na chale. (Day 12, `phase2_checks.py` me weakref probe se verify)
</details>

<details>
<summary>5. List ka `append` amortized O(1) kyun hai? Dict me `list` key kyun nahi chalti?</summary>

List dynamic array hai jisme capacity size se zyada hoti hai; resize par ~12.5% + chhota constant badhti hai (3.14.6 par formula `(n + (n >> 3) + 6) & ~3`), isliye resize kabhi kabhi hota hai aur n appends ka total copy-kaam O(n) (average ~8 copies per append). Dict key ka hash poori zindagi same rehna chahiye aur `==` ke saath consistent; list mutable hai, badalne par hash badalta aur entry kho jaati, isliye `list.__hash__` `None` (`unhashable type`). (Day 13)
</details>

<details>
<summary>6. Generator memory kyun bachata hai? GIL kab asar karta hai aur kab nahi?</summary>

Generator ek time par ek item banata hai (lazy), uska frame hi heap me rehta hai, poori sequence nahi: 105 MB file ke liye eager ~1116 MB peak vs generator pipeline ~0.15 MB; 1 GB file par bhi process ki peak ~22 MB (Day 14). GIL pure-Python CPU-bound kaam me threads ko parallel nahi hone deta (0.85x mila); IO-bound kaam me wait ke waqt GIL chhoda jaata hai isliye threads/asyncio kaam karte hain (6-8x); C-extension (hashlib/NumPy) jo GIL chhodte hain wahan bhi threads kaam karte hain (2.6-3.2x). (Day 14-15)
</details>

---

## 3. Hands-on

Roadmap task: **Same task: threads vs processes benchmark.** Hook: IO-bound `FakeLLM` calls (threads/async ka fayda) vs CPU-bound parsing.

**Pehle khud try karo.** `day15/` me:
1. `gil_benchmark.py`:
   - `cpu_task()` (pure-Python loop, bada `n`), `fake_llm_call()` (`time.sleep(0.5)`), aur `sha256_of(buf)` (50 MB buffer).
   - Har ek ke liye **sequential**, **`ThreadPoolExecutor`**, **`ProcessPoolExecutor`** ka time naapo aur speedup (`sequential / parallel`) print karo. IO-bound par `asyncio.gather` bhi (preview).
   - Khaali kaam par process pool ka **startup cost** alag naapo.
   - Windows ke liye `if __name__ == "__main__":` guard.
2. `race_demo.py`: 4 threads se shared counter badhao, beech me function call / `time.sleep(0)` daalke race dikhao, phir `Lock` se fix.
3. `profile_demo.py`: pipeline ko `cProfile` se profile karo, hotspot nikalo, `timeit` se fix confirm karo.
4. `phase2_checks.py`: Phase 2 ka ek-ek `assert` check.
5. `uvx mypy --strict day15/` pass karao.

<details>
<summary>Solution: `day15/gil_benchmark.py` (verified)</summary>

```python
"""Same task: sequential vs threads vs processes (CPU-bound aur IO-bound).

Chalao:  uv run day15/gil_benchmark.py
Windows par process "spawn" hota hai, isliye main block ka guard zaroori hai (Day 7: __name__ == "__main__").
Numbers is machine ke hain; trend (kaun kab jeetta hai) seekho.
"""

import asyncio
import hashlib
import os
import sys
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

CPU_N = 15_000_000  # ek CPU task me loop ki ginti (itna bada ki process startup ka kharcha dab jaye)


def cpu_task(n: int = CPU_N) -> int:
    """Pure-Python CPU kaam: claims parsing jaisa (bytecode chalta rehta hai, GIL pakda rehta hai)."""
    total = 0
    for i in range(n):
        total += i * i % 7
    return total


def fake_llm_call(delay: float = 0.5) -> str:
    """IO-bound: LLM/network ka wait (time.sleep GIL chhod deta hai)."""
    time.sleep(delay)
    return "ok"


def noop() -> None:
    pass


def call(fn: Callable[[], object]) -> object:
    return fn()


def sha256_of(buf: bytes) -> str:
    return hashlib.sha256(buf).hexdigest()  # C code, bade buffer par GIL chhod deta hai


def process_startup_cost(k: int) -> float:
    """Khaali kaam par bhi process pool shuru karne ka kharcha (Windows spawn par bada)."""
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=k) as ex:
        list(ex.map(call, [noop] * k))
    return time.perf_counter() - t0


def sequential(fn: Callable[[], object], k: int) -> float:
    t0 = time.perf_counter()
    for _ in range(k):
        fn()
    return time.perf_counter() - t0


def with_threads(fn: Callable[[], object], k: int) -> float:
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=k) as ex:
        list(ex.map(call, [fn] * k))
    return time.perf_counter() - t0


def with_processes(fn: Callable[[], object], k: int) -> float:
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=k) as ex:
        list(ex.map(call, [fn] * k))  # fn module-level hona chahiye (pickle)
    return time.perf_counter() - t0


async def with_asyncio(k: int) -> float:
    async def one() -> str:
        await asyncio.sleep(0.5)
        return "ok"

    t0 = time.perf_counter()
    await asyncio.gather(*(one() for _ in range(k)))
    return time.perf_counter() - t0


def report(label: str, fn: Callable[[], object], k: int, procs: bool = True) -> None:
    s = sequential(fn, k)
    th = with_threads(fn, k)
    line = f"  sequential {s:5.2f}s | threads {th:5.2f}s ({s / th:4.2f}x)"
    if procs:
        pr = with_processes(fn, k)
        line += f" | processes {pr:5.2f}s ({s / pr:4.2f}x)"
    print(label)
    print(line)


if __name__ == "__main__":
    print(f"Python {sys.version.split()[0]} | GIL enabled: {sys._is_gil_enabled()} | CPUs: {os.cpu_count()} | switch interval: {sys.getswitchinterval()}s")
    print(f"khaali kaam par 4 processes ka pool: {process_startup_cost(4):.2f}s (sirf startup + shutdown)")

    report("CPU-bound (pure Python loop) x4", cpu_task, 4)
    report("IO-bound (FakeLLM, 0.5s wait) x8", fake_llm_call, 8)
    print(f"  asyncio.gather x8: {asyncio.run(with_asyncio(8)):.2f}s")

    big = os.urandom(50_000_000)  # worker processes me ye dobara na bane, isliye main ke andar
    report("C-extension (sha256 of 50MB) x4", lambda: sha256_of(big), 4, procs=False)
```
Output ke liye upar 2.1 dekho. Poora run ~40-50 s lagta hai (CPU wale part me hi ~25 s).

**Kaun jeeta kyun:**
- CPU + threads: GIL ki wajah se serial + switching overhead (0.85x).
- CPU + processes: asli parallel, par startup + 4-core hardware ki limit (~1.6x, kabhi 1.9x).
- IO + threads/asyncio: wait overlap (6-8x); IO + processes: startup hi bhaari.
- `hashlib`: C code GIL chhodta hai, threads se 2.6-3.2x.
</details>

<details>
<summary>Solution: `day15/race_demo.py` (verified)</summary>

```python
"""GIL race condition se nahi bachata: read-modify-write ke beech switch ho jaye to update kho jaata hai."""

import sys
import threading
import time

THREADS = 4
PER_THREAD = 100_000


def noop() -> None:
    pass


def run(use_lock: bool, gap: str | None) -> int:
    counter = [0]
    lock = threading.Lock()

    def worker() -> None:
        for _ in range(PER_THREAD):
            if use_lock:
                lock.acquire()
            tmp = counter[0]  # read
            if gap == "sleep0":
                time.sleep(0)  # thread switch ki dawat
            elif gap == "call":
                noop()  # function call: switch ka mauka
            counter[0] = tmp + 1  # write
            if use_lock:
                lock.release()

    threads = [threading.Thread(target=worker) for _ in range(THREADS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return counter[0]


if __name__ == "__main__":
    expected = THREADS * PER_THREAD
    print("expected:", expected)
    print("beech me kuch nahi        :", run(False, None))
    print("beech me function call    :", run(False, "call"))
    print("beech me time.sleep(0)    :", run(False, "sleep0"))
    sys.setswitchinterval(1e-6)
    print("switch interval 1e-6 + call:", run(False, "call"))
    sys.setswitchinterval(0.005)
    print("Lock ke saath (sleep(0))  :", run(True, "sleep0"))
```
Output 2.1 me. (Race ke numbers har run me badlenge; "kuch kho gaya" wali baat stable hai.) Dhyan: `lock.acquire()/release()` ki jagah real code me `with lock:` use karo (exception par bhi release ho); yahan demo ko seedha rakhne ke liye explicit hai.
</details>

<details>
<summary>Solution: `day15/profile_demo.py` (verified)</summary>

```python
"""cProfile + timeit: pehle naapo, phir optimize karo (synthetic notes, koi PHI nahi)."""

import cProfile
import io
import pstats
import re
import time
import timeit

PHONE = re.compile(r"\b\d{3}[-.]\d{3}[-.]\d{4}\b")


def fake_llm_call(prompt: str) -> str:
    time.sleep(0.01)  # network wait ka stand-in
    return prompt.upper()


def redact(text: str) -> str:
    return PHONE.sub("[PHONE]", text)


def slow_unique_words(note: str) -> list[str]:
    out: list[str] = []
    for w in note.split():
        if w not in out:  # list me membership: O(n) har baar (Day 13)
            out.append(w)
    return out


def fast_unique_words(note: str) -> list[str]:
    return list(dict.fromkeys(note.split()))  # hash table, order bhi bachta hai


def pipeline(notes: list[str]) -> list[str]:
    results: list[str] = []
    for note in notes:
        clean = redact(note)
        unique = slow_unique_words(clean)
        results.append(fake_llm_call(" ".join(unique[:5])))
    return results


def make_notes(count: int = 20, words: int = 400) -> list[str]:
    return ["patient call 555-123-4567 " + " ".join(f"w{i}" for i in range(words)) for _ in range(count)]


def profile_pipeline(notes: list[str], sort: str, rows: int) -> str:
    pr = cProfile.Profile()
    pr.enable()
    pipeline(notes)
    pr.disable()
    out = io.StringIO()
    pstats.Stats(pr, stream=out).strip_dirs().sort_stats(sort).print_stats(rows)
    return out.getvalue()


if __name__ == "__main__":
    notes = make_notes()
    assert slow_unique_words(notes[0]) == fast_unique_words(notes[0])  # same result

    print(profile_pipeline(notes, "cumulative", 6))

    slow = min(timeit.repeat(lambda: slow_unique_words(notes[0]), number=20, repeat=5))
    fast = min(timeit.repeat(lambda: fast_unique_words(notes[0]), number=20, repeat=5))
    print(f"timeit (20 calls, best of 5): slow {slow:.4f}s | fast {fast:.4f}s | speedup {slow / fast:.1f}x")
```
Output 2.2 me. (`PHONE` ek compile kiya hua regex hai, Day 25 me detail.)
</details>

<details>
<summary>Solution: `day15/phase2_checks.py` (verified)</summary>

```python
"""Phase 2 (Day 9-15) revision: har din ka ek runnable check. Fail hua to AssertionError."""

import copy
import dis
import gc
import inspect
import sys
import weakref
from collections.abc import Generator


def check_day9_bytecode() -> None:
    code = compile("x = 24 * 60 * 60", "<demo>", "exec")
    assert 86400 in code.co_consts, "constant folding compile time par hona chahiye"
    ops = {i.opname for i in dis.get_instructions(code)}
    assert "STORE_NAME" in ops and "RETURN_VALUE" in ops


def check_day10_names_and_objects() -> None:
    a = [1, [2, 3]]
    b = a
    assert b is a  # binding, copy nahi
    shallow = copy.copy(a)
    deep = copy.deepcopy(a)
    assert shallow[1] is a[1] and deep[1] is not a[1]


def make_int(n: int) -> int:
    return int(str(n))  # runtime par banta hai


def check_day11_memory() -> None:
    assert make_int(256) is make_int(256)  # small int cache [-5, 256]
    assert make_int(257) is not make_int(257)
    s1 = "".join(["hel", "lo"])
    assert sys.intern(s1) is sys.intern("hello")


class Node:
    def __init__(self) -> None:
        self.other: Node | None = None


def check_day12_refcount_and_gc() -> None:
    gc.collect()
    gc.disable()
    try:
        a, b = Node(), Node()
        a.other, b.other = b, a
        probe = weakref.ref(a)
        del a, b
        assert probe() is not None  # cycle: refcount 0 nahi hua
        gc.collect()
        assert probe() is None  # GC ne cycle free kiya
    finally:
        gc.enable()


def check_day13_containers() -> None:
    lst: list[int] = []
    base = sys.getsizeof([])
    last_cap = 0
    for i in range(1, 100):
        lst.append(i)
        cap = (sys.getsizeof(lst) - base) // 8
        if cap != last_cap:  # resize hua: capacity formula se match honi chahiye
            assert cap == (i + (i >> 3) + 6) & ~3, (i, cap)
            last_cap = cap
    try:
        hash([1])
    except TypeError:
        pass
    else:
        raise AssertionError("list hashable nahi honi chahiye")
    assert {1: "a", True: "b", 1.0: "c"} == {1: "c"}


def squares() -> Generator[int, None, None]:
    n = 0
    while True:
        yield n * n
        n += 1


def check_day14_generators() -> None:
    g = squares()
    assert inspect.getgeneratorstate(g) == "GEN_CREATED"
    assert next(g) == 0 and next(g) == 1
    assert sys.getsizeof(g) < 300  # infinite sequence, par object chhota
    g.close()


def check_day15_gil() -> None:
    assert isinstance(sys._is_gil_enabled(), bool)
    assert sys.getswitchinterval() > 0


if __name__ == "__main__":
    checks = [
        check_day9_bytecode,
        check_day10_names_and_objects,
        check_day11_memory,
        check_day12_refcount_and_gc,
        check_day13_containers,
        check_day14_generators,
        check_day15_gil,
    ]
    for check in checks:
        check()
        print("ok  ", check.__name__)
    print("Phase 2 ke saare checks pass")
```
`uvx mypy --strict day15/` → `Success: no issues found in 4 source files`.
</details>

### Extra Practice 1 (Easy)
Neeche ke kaam ko **IO-bound** ya **CPU-bound** me bantao aur har ek ke liye kya chunoge (threads / asyncio / processes) batao: (a) 50 LLM API calls, (b) 1 lakh claims lines par regex se parsing (pure Python), (c) 100 PDF files disk se padhna, (d) 50 MB buffer ka SHA-256 (`hashlib`), (e) NumPy se embeddings ki similarity matrix.

<details>
<summary>Solution</summary>

- (a) **IO-bound** (network wait): `asyncio` ya threads; concurrency limit (rate limit/429) ke saath.
- (b) **CPU-bound pure Python**: processes (`ProcessPoolExecutor`), file ko chunks me baant ke; threads se fayda nahi (0.85x mila).
- (c) **IO-bound** (disk wait): threads/asyncio-with-threads; par chhoti files par overhead ka dhyan.
- (d) **CPU-bound par C code, GIL chhodta hai**: threads se 2.6-3.2x mila (`hashlib`).
- (e) **CPU-bound, NumPy C code me**: bahut operations GIL chhodte hain, isliye multi-threaded libraries/BLAS parallel chalti hain; alag se Python threads ki zaroorat aksar nahi. *(Ye NumPy ke baare me meri jaankari hai, maine NumPy yahan chalaya nahi: Day 34 me dekhenge.)*
</details>

### Extra Practice 2 (Medium)
20 `fake_llm_call(i)` (har ek 0.2 s) ko **5 worker threads** se chalao. Call number 7 ko `TimeoutError` uthane do. Sequential time, threaded time dikhao, aur batao ki exception kaise handle hogi (`submit` + `future.result()` vs `ex.map`).

<details>
<summary>Solution</summary>

```python
import time
from concurrent.futures import ThreadPoolExecutor

def fake_llm_call(i: int) -> str:
    time.sleep(0.2)
    if i == 7:
        raise TimeoutError(f"call {i} timed out")
    return f"answer {i}"

t = time.perf_counter()
for i in range(20):
    try:
        fake_llm_call(i)
    except TimeoutError:
        pass
print(f"sequential: {time.perf_counter() - t:.2f}s")               # 4.01s

t = time.perf_counter()
with ThreadPoolExecutor(max_workers=5) as ex:
    futures = [ex.submit(fake_llm_call, i) for i in range(20)]
    ok, failed = [], []
    for i, f in enumerate(futures):
        try:
            ok.append(f.result())           # thread ki exception yahan upar aati hai
        except TimeoutError as e:
            failed.append((i, str(e)))
print(f"5 workers: {time.perf_counter() - t:.2f}s | ok={len(ok)} failed={failed}")
# 5 workers: 0.81s | ok=19 failed=[(7, 'call 7 timed out')]

with ThreadPoolExecutor(max_workers=5) as ex:
    try:
        list(ex.map(fake_llm_call, range(20)))
    except TimeoutError as e:
        print("ex.map ne pehla error upar uthaya:", e)
```
- Time: 20 calls x 0.2 s = 4.0 s sequential; 5 workers par 20/5 = 4 "rounds" x 0.2 = **~0.8 s** (maine 0.81 s dekha).
- **`submit` + `future.result()`:** har future ka result/exception **alag** pakad sakte ho: ek fail ho to baaki 19 ke results mil jaate hain.
- **`ex.map(...)`:** result order me deta hai, par **pehla exception iterate karte waqt upar aa jaata hai** aur baaki results nahi milte. Alag-alag error handling chahiye to `submit` + `as_completed`/`result()`.
- Concurrency limit `max_workers` hai: LLM API ke rate limit (429) ko dhyan me rakhke chhota rakho.
</details>

---

## 4. AI Connection

**1. LLM calls IO-bound hain** (network wait): isliye Phase 5 me `asyncio` + `Semaphore` (concurrency limit) aur threads ka use. Aaj ka `fake_llm_call` isi ka mock hai: 8 calls ka 4 s sequential, **0.5-0.7 s** threads/asyncio me. Real API Phase 8 me aayegi (yahan koi real call nahi).

**2. Parsing/chunking CPU-bound hota hai.** Bade synthetic claims files ya PDFs ko text me badalna/chunk karna pure-Python CPU kaam hai: Day 30 (multiprocessing) me `ProcessPoolExecutor` se; processes ka startup kharcha yaad rakho (0.9-1.4 s Windows par), isliye bade kaam par hi.

**3. GIL chhodne wali libraries.** `hashlib`, NumPy (Day 34-35, embeddings ka math), compression: threads bhi kaam kar sakte hain. (NumPy/embeddings wala hissa abhi "not verified", Day 34 me dekhenge.)

**4. FastAPI/async me blocking call ka pitfall (Day 52).** `async def` ke andar `time.sleep` ya blocking `requests` call event loop ko jam kar deta hai: wahi "GIL/IO ka sahi tool chuno" soch, bas asyncio ke andar.

**5. Profile karke optimize karo.** LLM app ka profile aksar dikhata hai ki time **API wait** me hai (jaise 86% `time.sleep`): to Python code tune karne se zyada **kam calls (batching/caching/prompt chhota)** ya **parallel calls** asar karti hain. Cost aur latency dashboards Day 94 me.

---

## 5. Interview Questions

**Q1. GIL kya hai aur kyun hai? Kya GIL hone par Lock ki zaroorat nahi?**

<details>
<summary>Answer</summary>

GIL CPython ka global lock hai: ek interpreter me ek time par ek hi thread Python bytecode chalata hai. Wajah: memory management refcount par based hai aur har refcount update par alag lock bahut dheema hota; ek global lock simple hai aur single-thread speed + C extensions ke liye aasan. Par GIL tumhare **logic ko thread-safe nahi banata**: multi-step read-modify-write ke beech switch ho sakta hai (maine function call ke beech 4,00,000 ke bajay ~3,15,000 dekha), isliye shared state par `threading.Lock` zaroori hai.
</details>

**Q2. CPU-bound aur IO-bound kaam ke liye threads, processes aur asyncio me se kya chunoge?**

<details>
<summary>Answer</summary>

IO-bound (network/disk wait, LLM calls): threads ya asyncio, kyunki wait ke waqt GIL chhoda jaata hai (maine 8 calls par ~6-8x speedup dekha). CPU-bound pure Python: processes (har ka apna interpreter + GIL), jo threads se (0.85x) behtar par startup/pickling ka kharcha leta hai (Windows spawn par ~1 s) aur data copy hota hai. CPU-bound par C-extension jo GIL chhodti hai (hashlib/NumPy): threads bhi chalte hain. Free-threaded build (3.13+ optional) me threads CPU kaam par bhi parallel ho sakte hain, par abhi default nahi aur support/performance version ke docs se dekhna.
</details>

**Q3. `cProfile` aur `timeit` me kya farak? `tottime` aur `cumtime`?**

<details>
<summary>Answer</summary>

`cProfile` poore program ko function-wise profile karta hai (kaun sa function time kha raha hai); `timeit` ek chhote snippet ko baar-baar chalake (GC band, `min` of repeats) sahi micro-benchmark deta hai. `tottime` function ka apna time (andar ke calls ke bina), `cumtime` kul time (sub-calls samet). `cProfile` deterministic hai, isliye overhead hai (maine function-call-heavy code par ~3x dekha): relative hotspot dekho, absolute speed nahi. Pehle profile karo, phir optimize, aur Amdahl's law yaad rakho (chhote hissa ko tez karne ka fayda chhota).
</details>

---

**Phase 2 khatam.** Agla step: `day15/` ko `python-ai-journey` me commit karo. Phase 3 (OOP) shuru karne se pehle upar ke 6 evaluation questions bina dekhe jawab do. **Ek naya din ab beech me hai:** Day 16 (SQL + SQLite bridge). Jab ready ho to bolo **"Day 16 start karo"**.
