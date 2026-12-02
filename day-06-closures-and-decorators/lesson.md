# Day 06: Closures & Decorators

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 1, Day 6
>
> **Verified on:** Windows, Python 3.14.6, uv 0.11.29. Saare examples aur exercise solutions maine chalake dekhe hain; outputs asli hain (memory addresses jaise `0x...` har run me badalte hain).
> **Type hints:** Day 8 se pehle nahi use karte, isliye code me nahi hain.
> **Code file:** `day06/toolkit.py` (hands-on ka poora solution, verified).

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum nested functions, LEGB scope rule, `global`/`nonlocal`, **closures** (`__closure__`, cell objects, late-binding gotcha), aur phir **decorators** (`@x` ka matlab `f = x(f)`, `functools.wraps`, arguments wale decorators, stacking) seekhenge.

GenAI/FDE kaam me decorators har jagah hain: LLM call par `@retry`, `@timer`, `@log_calls`; FastAPI ka `@app.get`; tools register karne ke liye `@tool`; healthcare me `@audit_log` (kisne kaunsa patient record dekha). Ye sab "closure + function as argument" hai, aur aaj wahi andar se dekhenge.

---

## 2. Theory

### 2.1 Nested functions, LEGB rule, `global` / `nonlocal`

**Concept:** Python function ke andar function define kar sakta hai. Jab Python koi naam dhoondhta hai, to 4 jagah order me dekhta hai: **L**ocal → **E**nclosing (bahar wale functions) → **G**lobal (module) → **B**uilt-in (`len`, `print`...). Pehla match jeetta hai.

**JS/PHP comparison:**
- JS me `let/const` **block scope** hota hai (`{}` ke andar). Python me **sirf function (aur module/class) scope** hai: `if`, `for`, `while` naya scope nahi banate. Loop ka variable loop ke baad bhi zinda rehta hai.
- JS me bahar ka variable andar seedha assign ho jaata hai. Python me assign karte hi naam **local** ban jaata hai, jab tak `global`/`nonlocal` na bolo.
- PHP me function ke andar bahar ke variable dikhte hi nahi (`global $x` ya `use ($x)` chahiye). Python me **read** automatically hota hai.

```python
x = "global"
def outer():
    x = "enclosing"
    def inner():
        x = "local"
        return x
    return inner(), x      # inner ka x alag, outer ka x alag

print(outer(), x)
import builtins
print(len is builtins.len)  # B level: built-ins ek module me rehte hain
```
```
('local', 'enclosing') global
True
```

**`global` aur `nonlocal`:** bahar ka variable **rebind** (assign) karna ho to batana padta hai:
```python
count = 0
def g():
    global count        # module-level count
    count += 1
g(); g(); print(count)  # 2

def make_counter():
    n = 0
    def inc():
        nonlocal n      # enclosing function ka n
        n += 1
        return n
    return inc
c = make_counter()
print(c(), c(), c())    # 1 2 3
```

**Under the hood:** Compile time par Python har function ka bytecode banate waqt **decide kar leta hai** ki har naam local hai, free (enclosing) hai ya global. Rule: agar function ke andar kahin bhi `name = ...` (ya `+=`) hai, to `name` **poore function me local** hai, chahe assignment neeche ho. `global`/`nonlocal` bolne par ye decision badal jaata hai. Ye runtime pe nahi, compile time par tay hota hai, isliye error bhi alag type ka aata hai (neeche).

**Common mistake / gotcha:** `UnboundLocalError`:
```python
count = 0
def bad():
    count += 1          # count += 1 matlab count = count + 1 -> count LOCAL ban gaya, par abhi value nahi
try:
    bad()
except UnboundLocalError as e:
    print(type(e).__name__, e)
print(bad.__code__.co_varnames)   # ('count',)  -> compiler ne count ko local mana
```
```
UnboundLocalError cannot access local variable 'count' where it is not associated with a value
('count',)
```
Fix: `global count` (ya behtar: global state hi mat rakho, value parameter me lo / return karo). Sirf `print(count)` karne se ye error nahi aata, kyunki wahan assignment nahi hai.

---

### 2.2 Closures: `__closure__`, cell objects, late-binding

**Concept:** **Closure** = ek inner function **+** bahar ke function ke wo variables jo wo use karta hai, aur jo bahar wala function khatam hone ke baad bhi zinda rehte hain. Analogy: inner function ek **bag** lekar nikalta hai jisme bahar wale ke zaroori variables hain; bahar wala ghar chhod chuka, bag saath hai.

**JS/PHP comparison:** JS closures bilkul aise hi hain (aur tumne bahut likhe honge). PHP me `function() use ($x)` closure banata hai, par `use` **value copy** karta hai (jab tak `&$x` na ho); Python/JS **variable** capture karte hain, value nahi. Yehi aage late-binding ka karan hai.

```python
def make_multiplier(k):
    def mul(x):
        return x * k          # k = free variable (bahar se aaya)
    return mul

double = make_multiplier(2)   # make_multiplier khatam, par k=2 zinda hai
print(double(5))
print(double.__code__.co_freevars)               # ('k',)
print(double.__closure__)                        # tuple of cell objects
print(double.__closure__[0].cell_contents)       # 2
print(make_multiplier.__closure__)               # None -> ye closure nahi, sirf bahar wala
```
```
10
('k',)
(<cell at 0x...: int object at 0x...>,)
2
None
```

**Under the hood:** Jo variable inner function use karta hai, usse compiler **cell variable** bana deta hai: ek chhota heap object ("cell") jo value ka reference rakhta hai. Outer function ka local stack pe nahi, cell me rehta hai (`make_multiplier.__code__.co_cellvars == ('k',)`). Inner function object ke `__closure__` tuple me wahi cell(s) hote hain, aur `co_freevars` me unke naam. Function khatam hone par frame hat jaata hai, par cell ko closure pakde hai, isliye garbage collect nahi hota.

Do functions **ek hi cell share** kar sakte hain, isliye ek ka badlaav doosra dekhta hai:
```python
def pair():
    n = 0
    def inc():
        nonlocal n
        n += 1
    def get():
        return n
    return inc, get
inc, get = pair()
print(inc.__closure__[0] is get.__closure__[0])   # True -> same cell
inc(); inc(); print(get())                        # 2
```

**Common mistake / gotcha: loop me late-binding.** Closure **variable** pakadta hai, uski us waqt ki value nahi. Variable ki value tab dekhi jaati hai jab function **chalta** hai:
```python
fs = [lambda: i for i in range(3)]
print([f() for f in fs])            # [2, 2, 2]  <- sab ek hi i dekhte hain, jo loop ke baad 2 hai

# Fix 1: default argument (value define time par bind hoti hai)
fs = [lambda i=i: i for i in range(3)]
print([f() for f in fs])            # [0, 1, 2]

# Fix 2: factory function (har call ka apna i, apna cell)
def mk(i):
    return lambda: i
print([mk(i)() for i in range(3)])  # [0, 1, 2]

# Fix 3: functools.partial
from functools import partial
def show(i): return i
print([partial(show, i)() for i in range(3)])   # [0, 1, 2]
```
```
[2, 2, 2]
[0, 1, 2]
[0, 1, 2]
[0, 1, 2]
```
Python me `for` loop naya scope nahi banata, isliye saari lambdas **ek hi** `i` (ek hi cell) share karti hain. (JS me `var` ke saath yahi bug hota tha; `let` har iteration ko naya binding deta hai, Python me aisa nahi.) Ye Day 5 ke mutable-default jaisi hi family ki galti hai: kab bind hota hai, ye samajhna.

---

### 2.3 Decorator = closure + function as argument; `@x` ka matlab `f = x(f)`

**Concept:** Decorator ek function hai jo **ek function leta hai aur ek (naya/wrapped) function return karta hai**. Ye Day 5 ka "functions are objects" + aaj ka closure ka combination hai.

**JS/PHP comparison:** JS me decorators abhi language ka stable hissa nahi hain (TC39 proposal); JS me tum higher-order function likhte ho: `const wrapped = withLogging(fn)`. Python me wahi cheez `@` syntax se. PHP me closest cheez attributes/middleware hain, par ye mechanism alag hai.

```python
def shout(func):
    def wrapper(*args, **kwargs):      # *args/**kwargs: kisi bhi signature ke liye (Day 5)
        print("before")
        result = func(*args, **kwargs) # func closure ke through yaad hai
        print("after")
        return result
    return wrapper

@shout
def greet(name):
    "Greet someone"
    return f"hi {name}"

print(greet("Ali"))
print(greet.__name__, greet.__doc__)
print(greet.__closure__[0].cell_contents)    # asli greet wahan chhupa hai
```
```
before
after
hi Ali
wrapper None
<function greet at 0x...>
```
`@shout` upar likhna **bilkul** yeh hai:
```python
def greet(name): ...
greet = shout(greet)      # naam greet ab wrapper ko point karta hai
```
Dekho: `greet.__name__` ab `"wrapper"` hai aur docstring `None`. Asli function ka pata `__closure__` me hai. Ye hi agle subtopic ka problem hai.

**Under the hood:**
1. `def greet` chalta hai → function object banta hai.
2. Decorator **turant, definition time par** ek baar chalta hai (call time par nahi): `greet = shout(greet)`.
3. Ab `greet("Ali")` asal me `wrapper("Ali")` hai, jo closure se asli `func` ko call karta hai.

Isliye decorator ka body (wrapper ke bahar wala code) import hote hi chal jaata hai:
```python
def reg(f):
    print("decorating", f.__name__)
    return f
@reg
def a(): pass
print("after def")
# decorating a
# after def
```
Ye **registry pattern** hai: decorator function ko wrapper me lapetne ke bajay dict me daal ke wapas de deta hai. FastAPI ka `@app.get("/x")` aur agent tools yahi karte hain:
```python
TOOLS = {}
def tool(f):
    TOOLS[f.__name__] = f
    return f

@tool
def lookup_patient(pid):
    return {"id": pid}

print(TOOLS["lookup_patient"](7))   # {'id': 7}
```

**Common mistake / gotcha:** wrapper me **`return` bhool jaana** (original ka result gum ho jaata hai) aur `*args, **kwargs` na lena:
```python
def bad(func):
    def wrapper(*a, **k):
        func(*a, **k)         # return nahi kiya!
    return wrapper
@bad
def add(a, b): return a + b
print(add(1, 2))              # None
```

---

### 2.4 `functools.wraps`

**Concept:** Wrapper original function ki pehchaan (`__name__`, `__doc__`, signature) kha jaata hai. Isse debugging, logs, tracebacks, aur FastAPI/introspection tools (jo signature padhte hain) toot sakte hain. `@functools.wraps(func)` wrapper par original ki pehchaan copy kar deta hai.

```python
import functools, inspect

def shout2(func):
    @functools.wraps(func)          # <- ye line
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@shout2
def greet3(name):
    "Greet someone"
    return f"hi {name}"

print(greet3.__name__, greet3.__doc__)
print(greet3.__wrapped__)                 # asli function ka direct reference
print(inspect.signature(greet3))          # (name)  <- *args/**kwargs nahi
```
```
greet3 Greet someone
<function greet3 at 0x...>
(name)
```
(Bina `wraps` ke `inspect.signature(greet)` `(*args, **kwargs)` dikhata hai.)

**Under the hood:** `wraps` khud ek decorator hai (decorator with arguments, 2.5 dekho) jo `functools.update_wrapper` chalata hai: `__module__`, `__name__`, `__qualname__`, `__doc__`, `__dict__` copy karta hai aur `wrapper.__wrapped__ = func` set karta hai. `inspect.signature` `__wrapped__` ko follow karke asli signature batata hai.

**Common mistake / gotcha:** `wraps` bhool jaana. Tab saare decorated functions ka naam `wrapper` dikhta hai (logs/tracebacks me), aur kuch tools (FastAPI dependency/route inspect, `help()`) galat signature dekhte hain. **Rule:** har decorator me `@functools.wraps(func)` lagao.

---

### 2.5 Decorators with arguments (`@retry(times=3)`) aur stacking

**Concept:** `@retry(times=3)` me `retry(times=3)` **pehle call hota hai** aur ek decorator return karta hai; phir `@` us decorator ko function par lagata hai. Matlab **3 layers**: outer (arguments leta hai) → decorator (function leta hai) → wrapper (call leta hai).

```python
import functools

def repeat(times):                       # layer 1: arguments
    def decorator(func):                 # layer 2: function
        @functools.wraps(func)
        def wrapper(*args, **kwargs):    # layer 3: call
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(times=3)           # == hello = repeat(times=3)(hello)
def hello():
    print("hello")
    return 1

hello()    # hello hello hello
```

**Stacking:** neeche wala decorator **pehle** lagta hai (function ke sabse paas), upar wala baad me. Matlab `@A @B def f` = `f = A(B(f))`. Call karte waqt A ka code bahar, B andar:
```python
def tag(name):
    def d(f):
        @functools.wraps(f)
        def w(*a, **k):
            print("enter", name)
            r = f(*a, **k)
            print("exit", name)
            return r
        return w
    return d

@tag("A")
@tag("B")
def work(): print("work")

work()
```
```
enter A
enter B
work
exit B
exit A
```
Pyaaz ki parat jaisa: A sabse bahar wali parat, `work` beech me.

**Under the hood:** Stacking = decorators ki chain: `work = tag("A")(tag("B")(work))`. Har layer ka apna closure/cell hai (`name` har ek me alag).

**Common mistake / gotcha:** Arguments wale decorator me **`()` bhool jaana**:
```python
@repeat            # galat: () nahi lagaya
def oops(): pass
oops()
# TypeError: repeat.<locals>.decorator() missing 1 required positional argument: 'func'
```
Kyunki `oops = repeat(oops)` ho gaya, yaani `times=oops`, aur `oops` ab inner `decorator` function hai. Error message me `repeat.<locals>.decorator` dekhke pehchaan jaao.

---

### 2.6 Ab samajh aayega: `@property`, `@classmethod`, `@dataclass`, `@app.get`

Ye sab decorators hi hain. OOP (Phase 2/3) me detail me aayenge, abhi sirf pehchaan:
```python
from dataclasses import dataclass

class P:
    def __init__(self): self._x = 5
    @property                 # x = property(x): method ko attribute jaisa bana deta hai
    def x(self): return self._x

print(P().x, type(P.__dict__["x"]))   # 5 <class 'property'>

@dataclass                    # class lekar uska __init__/__repr__ generate karke class return karta hai
class Msg:
    role: str
    text: str
print(Msg("user", "hi"))              # Msg(role='user', text='hi')
```
- `@classmethod`, `@staticmethod`: method ko wrap karte hain (descriptor protocol, Phase 2).
- `@dataclass`: **class decorator**; decorator function ko hi nahi, class ko bhi lapet sakta hai.
- `@app.get("/patients")` (FastAPI): arguments wala decorator + registry; route table me function register karke wahi function wapas deta hai.
- `@functools.lru_cache`: cache wrapper, jiske andar dict closure me hai (`fib.cache_info()` dikhata hai).

(Class decorators ka naya syntax nahi hai: `@dataclass` ka matlab `Msg = dataclass(Msg)`, bas.) Note: `Msg` me `role: str` jaise annotations hain, par type hints ka poora topic Day 8 me hai; yahan sirf `@dataclass` ki pehchaan ke liye hain.

---

## 3. Hands-on: Decorator Toolkit (`@timer`, `@retry(times=3)`, `@log_calls`, `@audit_log`)

**Pehle khud try karo.** `day06/toolkit.py` me:
1. `@timer`: function ka chalne ka time `ms` me print kare (`time.perf_counter()`), exception par bhi.
2. `@log_calls`: naam, arguments aur result print kare.
3. `@retry(times=3)`: exception par dobara try kare, aakhri attempt par error upar jaane de.
4. `FakeLLM` class jiska `call()` pehli 2 baar `ConnectionError` raise kare, phir kaam kare. `call()` par `@retry(times=3)` lagao.
5. `@audit_log(user=...)`: har call ka `(user, function name, args)` ek list `AUDIT_TRAIL` me daale (synthetic patient IDs).
6. `@timer` aur `@log_calls` ko stack karke test karo.

Sabse pehle `wraps` lagana mat bhoolna.

<details>
<summary>Solution (`day06/toolkit.py`, verified)</summary>

```python
import functools
import time


def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:  # exception aaye tab bhi time print ho
            ms = (time.perf_counter() - start) * 1000
            print(f"[timer] {func.__name__} took {ms:.1f} ms")
    return wrapper


def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[log] {func.__name__} args={args} kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"[log] {func.__name__} -> {result!r}")
        return result
    return wrapper


def retry(times=3, delay=0):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"[retry] {func.__name__} attempt {attempt}/{times} failed: {e}")
                    if attempt == times:
                        raise  # aakhri attempt: error upar jaane do
                    time.sleep(delay)
        return wrapper
    return decorator


AUDIT_TRAIL = []  # asli app me ye DB/append-only log hota


def audit_log(user):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            AUDIT_TRAIL.append((user, func.__name__, args))
            return func(*args, **kwargs)
        return wrapper
    return decorator


class FakeLLM:
    """Flaky mock: pehli `fail_first` calls fail, phir chal padta hai."""

    def __init__(self, fail_first=2):
        self.calls = 0
        self.fail_first = fail_first

    @retry(times=3)
    def call(self, prompt):
        self.calls += 1
        if self.calls <= self.fail_first:
            raise ConnectionError("503 service unavailable")
        return f"answer to: {prompt}"


@timer
@log_calls
def add(a, b):
    return a + b


@audit_log(user="dr_smith")
def read_record(patient_id):
    return {"id": patient_id, "note": "synthetic"}


add(2, 3)
print(FakeLLM(fail_first=2).call("hello"))
try:
    FakeLLM(fail_first=5).call("hello")
except ConnectionError as e:
    print("gave up:", e)
read_record(7)
read_record(9)
print(AUDIT_TRAIL)
```

Output (`uv run day06/toolkit.py`; time `0.0 ms` machine par badal sakta hai):
```
[log] add args=(2, 3) kwargs={}
[log] add -> 5
[timer] add took 0.0 ms
[retry] call attempt 1/3 failed: 503 service unavailable
[retry] call attempt 2/3 failed: 503 service unavailable
answer to: hello
[retry] call attempt 1/3 failed: 503 service unavailable
[retry] call attempt 2/3 failed: 503 service unavailable
[retry] call attempt 3/3 failed: 503 service unavailable
gave up: 503 service unavailable
[('dr_smith', 'read_record', (7,)), ('dr_smith', 'read_record', (9,))]
```

**Dhyan dene wali baatein:**
- `@retry` method par bhi chala (`self` bas `args[0]` ban ke `*args` me aa gaya), isliye `*args, **kwargs` zaroori hai.
- Stack order: `@timer` upar hai, isliye timer bahar se, `log_calls` andar se. Isliye `[log]` pehle print hua, `[timer]` baad me.
- `except Exception` (na ki bare `except:`) rakha, taaki `KeyboardInterrupt` retry me na fanse.
- Asli retry me `delay` ke saath exponential backoff aur sirf **transient** errors (timeout, 429/503) par retry hota hai; validation error par retry karna bekaar hai. Yahan simple version hai.
- `audit_log` me sirf args log kiye. Asli healthcare app me PHI log me mat likho (patient ID bhi saavdhani se); ye synthetic demo hai.
</details>

### Extra Practice 1 (Easy)
`@once` decorator likho: function sirf pehli baar chale, aage ki calls **pehla result** return karein (function dobara na chale).

<details>
<summary>Solution</summary>

```python
import functools

def once(func):
    @functools.wraps(func)
    def wrapper(*a, **k):
        if not wrapper.called:
            wrapper.called = True
            wrapper.value = func(*a, **k)
        return wrapper.value
    wrapper.called = False       # function object par attribute (functions objects hain!)
    return wrapper

@once
def init():
    print("init!")
    return 42

print(init(), init())
```
```
init!
42 42
```
`init!` sirf ek baar print hua. State wrapper function ke attribute me rakhi (alternative: closure variable + `nonlocal`).
</details>

### Extra Practice 2 (Medium)
`@count_calls` likho jo `nonlocal` se count rakhe aur `f.calls` se bahar dikhaye. Phir `retry_on(*exc_types, times=3)` likho jo **sirf diye gaye exceptions** par retry kare (`ValueError` par retry nahi, turant error).

<details>
<summary>Solution</summary>

```python
import functools

def count_calls(func):
    count = 0
    @functools.wraps(func)
    def wrapper(*a, **k):
        nonlocal count           # rebind karna hai, isliye nonlocal
        count += 1
        wrapper.calls = count
        return func(*a, **k)
    wrapper.calls = 0
    return wrapper

@count_calls
def f(): pass
f(); f(); f()
print(f.calls)                   # 3


def retry_on(*exc_types, times=3):
    def d(func):
        @functools.wraps(func)
        def w(*a, **k):
            for i in range(1, times + 1):
                try:
                    return func(*a, **k)
                except exc_types:        # tuple of exception classes chalta hai
                    if i == times:
                        raise
        return w
    return d

calls = {"c": 0}

@retry_on(ConnectionError, times=2)
def g():
    calls["c"] += 1
    raise ValueError("not retried")

try:
    g()
except ValueError as e:
    print("ValueError, no retry, calls =", calls["c"])   # calls = 1
```
```
3
ValueError, no retry, calls = 1
```
</details>

---

## 4. AI Connection

**1. `@retry` + LLM API (Phase 8 ka base).** Asli LLM APIs 429 (rate limit), 503, timeout dete hain. Wahi `@retry` jo `FakeLLM.call()` par chala, asli `client.messages.create()` ke wrapper par lagega. Production me **exponential backoff + jitter** aur sirf retriable errors. (Abhi mock hai; asli API Phase 8 me, isliye yahan "not verified" against any real SDK.)

**2. Tool registry.** `@tool` jo function ko dict me register kare (2.3 wala), phir LLM ka bheja naam `TOOLS[name](**args)` se call hota hai. Frameworks `@tool` decorator ke saath `inspect.signature` / `__doc__` padhke LLM ko tool ka JSON schema banake dete hain; isi liye `functools.wraps` zaroori hai (warna signature/docstring gum).

**3. Observability & compliance.** `@timer` (latency), `@log_calls` (prompts/responses ka trace), `@audit_log` (HIPAA-style "kisne kya access kiya" trail) ek hi jagah lagte hain, business code ko chhuye bina.

**4. FastAPI.** `@app.get("/patients/{id}")` = tumhara hi `@tool` registry pattern + arguments wala decorator.

---

## 5. Interview Questions

**Q1. `@decorator` ka bina `@` wala equivalent kya hai? `functools.wraps` kyun lagate hain?**

<details>
<summary>Answer</summary>

`@decorator` upar `def f` ke likhna `f = decorator(f)` ke barabar hai, aur ye definition time par ek baar chalta hai. Bina `wraps` ke wrapper original ka `__name__`, `__doc__`, signature kha jaata hai (sab `wrapper` dikhta hai), jisse debugging aur introspection (FastAPI, `help`, `inspect.signature`) kharab hoti hai. `@functools.wraps(func)` ye metadata copy karta hai aur `__wrapped__` set karta hai.
</details>

**Q2. Closure kya hai, `nonlocal` kab chahiye, aur loop me lambdas ka late-binding bug kya hai?**

<details>
<summary>Answer</summary>

Closure = inner function + wo enclosing variables jo wo use karta hai, jo cell objects me (`__closure__`) outer function khatam hone ke baad bhi zinda rehte hain. `nonlocal` tab chahiye jab inner function enclosing variable ko **rebind** (assign/`+=`) kare; sirf read ke liye nahi chahiye. Late-binding: closure **variable** pakadta hai, value nahi, aur loop me saari lambdas ek hi variable/cell share karti hain, isliye call ke waqt sab ko last value milti hai (`[lambda: i for i in range(3)]` → `[2, 2, 2]`). Fix: default arg `lambda i=i: i`, factory function, ya `functools.partial`.
</details>

**Q3. `@retry(times=3)` jaisa decorator with arguments kaise kaam karta hai? `@retry` (bina `()`) lagao to kya hota hai?**

<details>
<summary>Answer</summary>

Teen layers: `retry(times)` arguments leke `decorator` return karta hai, `decorator(func)` function leke `wrapper` return karta hai, `wrapper(*args, **kwargs)` actual call handle karta hai. `@retry(times=3)` = `f = retry(times=3)(f)`. Bina `()` ke `f = retry(f)` ho jaata hai, yaani function `times` parameter me chala jaata hai aur `f` ab inner `decorator` function ban jaata hai, to call karne par `TypeError: ... missing 1 required positional argument: 'func'` aata hai.
</details>

---

**Agla step:** `day06/` ka code `python-ai-journey` me commit karo (Phase 1 project #3: Decorator toolkit). Jab ready ho to bolo **"Day 7 start karo"**.
