# Python → GenAI, Agentic AI & FDE Engineer: Roadmap v2
### Applied AI track: Python + FastAPI se AI products banana

> **Status:** Work in progress. Phase by phase add ho raha hai. Har phase add hone ke baad evaluate karenge, phir agla.
> **Backup:** Original roadmap [python-genai-agentic-roadmap.md](python-genai-agentic-roadmap.md) bilkul untouched hai. Ye v2 usi se bana hai, discussion ke decisions ke saath.

---

## Goal

Teen goals: **Generative AI**, **Agentic AI**, **Forward Deployed Engineering (FDE)**. Python ecosystem utna hi jitna in teeno ke liye chahiye.

**Scope:** AI applications banana (models ko use karke products). ML/DL/model training/research is roadmap me **nahi** hai.
**System design / scale / load testing:** alag roadmap me, baad me.

## Daily format

Har din ka lesson ek `.md` file me, folder `day-XX-topic-name/lesson.md`. Structure:
1. Aaj kya seekhenge aur kyun
2. Theory (concept, JS/PHP comparison, under the hood, code, gotcha)
3. Hands-on (khud try karo + solution `<details>` me + 2 extra exercises)
4. AI Connection (jahan natural fit ho)
5. Interview questions
6. Mini quiz

**Examples ka rule:** jahan AI ya **medical (US healthcare: EHR, billing, claims)** example naturally fit ho wahan wahi lenge, force nahi karenge. Real patient data kabhi nahi, sirf synthetic/public data. Early phases me real LLM API key nahi chahiye (fake/mock use hoga).

## Fixed decisions (abhi tak)

- Internals **7 din**, OOP **5 din**, Closures & Decorators ka **alag din** (OOP se pehle).
- Phase 7 (Backend) **19 din** + OTel basics + 2 DB din (Postgres/MySQL, MongoDB).
- **DB thread:** Day 16 SQLite, Day 47 PostgreSQL + MySQL, Day 58 MongoDB, aur beech me 19 chhote "DB corner" (har ek CRUD/joins ka thoda hissa).
- Phase 11 (Production & FDE) **8 din**.
- **OpenTelemetry** 3 din (Phase 7, 10, 11) + evals/observability thread.
- Order dependency ke hisaab se: Docker DB se pehle (2+2 split), tool safety Phase 10 ke shuru me.
- Capstone: **Claims Pre-authorization Assistant** (Clinical Document Intelligence + insurance policy RAG + claim checklist agent).
- Interview-prep thread poore roadmap me, aur end me 2-3 dedicated din.

## Phases overview (din ke counts approximate; final numbering har phase add hone par fix hogi)

| Phase | Topic | Din | Status |
|---|---|---|---|
| 0 | Setup & Modern Tooling (Day 1-2) | 2 | **Ready (neeche)** |
| 1 | Core Python + Closures & Decorators (Day 3-8) | 6 | **Ready (neeche)** |
| 2 | Python Internals (Day 9-15) | 7 | **Ready (neeche)** |
| 2B | SQL + SQLite bridge, DB thread ki shuruaat (Day 16) | 1 | **Ready (neeche)** |
| 3 | OOP (Day 17-21) | 5 | **Ready (neeche)** |
| 4 | Pythonic Code + Standard Library (Day 22-28) | 7 | **Ready (neeche)** |
| 5 | Concurrency & Async (Day 29-33) | 5 | **Ready (neeche)** |
| 6 | Data Essentials for AI (Day 34-39) | 6 | **Ready (neeche)** |
| 7 | Backend: Pydantic, FastAPI, DB, Auth, Redis, Docker, OTel (Day 40-61) | 22 | **Ready (neeche)** |
| 8 | GenAI Foundations + Evals basics (Day 62-70) | 9 | **Ready (neeche)** |
| 9 | RAG (Day 71-78) | 8 | **Ready (neeche)** |
| 10 | Agentic AI: tool safety, LangGraph, MCP, OTel tracing (Day 79-88) | 10 | **Ready (neeche)** |
| 11 | Production & FDE (Day 89-96) | 8 | **Ready (neeche)** |
| 12 | Capstone: Pre-auth Assistant (Day 97-106) + Interview & Portfolio Prep (Day 107-109) | 13 | **Ready (neeche)** |
| Thread | Evals/observability, mini projects, interview prep | ~10 | Woven in |

Total lagbhag **~109 din** (final count neeche summary me).

---

## Phase 0: Setup & Modern Tooling (Day 1-2)

*Goal: ek aisa Python workflow jo pura course chalega: `uv`, linting, type checking, testing.*

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 1** | **Python Setup & uv** | • Python 3.12/3.13 install<br>• `uv` install karna<br>• `uv init`, `uv add`, `uv run`<br>• virtual environment ka concept (Node ke `node_modules` se compare)<br>• `pyproject.toml` (= `package.json`)<br>• `python -m`<br>• REPL | Project `python-ai-journey` banao, `uv add requests`, ek script chalao jo GitHub API se tumhara profile laaye | GitHub API (setup ka kaam, AI/medical force nahi) |
| **Day 2** | **Dev Tooling (ruff, mypy, pytest)** | • `ruff` (linting + formatting)<br>• `mypy` basics (sirf itne type hints jitne mypy ko chahiye; deep type hints Phase 1 me)<br>• `pytest`: pehla test, `assert`, `parametrize`<br>• Jupyter / VS Code notebooks (`uv add --dev ipykernel`)<br>• `.gitignore` for Python | Ek function likho, uska test likho, ruff aur mypy dono pass karao | `classify_blood_pressure(systolic, diastolic)` jaisa chhota medical function, tests ke saath |

**Day 1 lesson (ban chuka hai):** [day-01-python-setup-and-uv/lesson.md](day-01-python-setup-and-uv/lesson.md)

### Phase 0 ke end me tumhare paas kya hona chahiye
- `python-ai-journey/` project, `uv` se chalta hua, GitHub par push kiya hua.
- `pyproject.toml` me `requests` (runtime) aur `pytest`, `ruff`, `mypy` (dev) dependencies.
- Ek script jo GitHub API se profile laati hai, aur ek function jiske tests pass hote hain.
- Dev commands yaad: `uv run`, `uv add`, `uv add --dev`, `uv sync`, `uv run ruff check`, `uv run mypy .`, `uv run pytest`.

### Phase 0 ka evaluation (agla phase shuru karne se pehle)
Mini quiz (Day 1 lesson me hai) + ye check:
1. `.venv` git me kyun nahi jaata aur kaise dobara banta hai?
2. `pyproject.toml` aur `uv.lock` me farak?
3. Ruff, mypy, pytest me se har ek kya check karta hai?
4. Naye machine par project ko ek command me kaise chalu karoge?

---

---

## Phase 1: Core Python + Closures & Decorators (Day 3-8)

*JS developer ke liye: sirf farak aur Python-specific cheezein. Syntax jaldi, internals ka hint de dete hain, deep internals Phase 2 me.*

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 3** | **Data Types & Strings** | • Dynamic + strong typing (`"1" + 1` error deta hai, JS jaisa nahi)<br>• `int` (arbitrary precision), `float` (+ precision gotcha), `bool`, `None`<br>• truthiness<br>• strings: slicing, methods, f-strings, multiline<br>• `input`/`print` | String utilities: slugify, word count, palindrome | `normalize_patient_name("  doE, JOHN ")` aur prompt template banane ke liye f-strings |
| **Day 4** | **Collections & Comprehensions** | • `list`, `tuple`, `dict`, `set`: operations, slicing, unpacking (`a, *b = ...`)<br>• comprehensions (list/dict/set)<br>• `enumerate`, `zip`, `sorted(key=...)`, `any/all` | Ek paragraph se word frequency counter + top 10 words | Synthetic encounter records se ICD-10 codes ka frequency count; chat `messages` list/dict ka shape |
| **Day 5** | **Control Flow & Functions** | • `if/elif`, `match` (pattern matching)<br>• loops, `for...else`, walrus `:=`<br>• functions: default args (**mutable default trap**), `*args`/`**kwargs`, keyword-only, positional-only<br>• `lambda`<br>• functions as first-class objects | Calculator jo `match` use kare + mutable default bug dikhao | Mutable default bug: `def add_note(note, notes=[])` (patient notes jo ek patient se doosre me leak ho jaate hain) |
| **Day 6** | **Closures & Decorators** *(naya din)* | • Nested functions, LEGB rule, `global`/`nonlocal`<br>• **Closures**: `__closure__`, cell objects, loop me late-binding gotcha<br>• Decorator = closure + function as argument; `@x` ka matlab `f = x(f)`<br>• `functools.wraps`<br>• Decorators with arguments (`@retry(times=3)`), stacking<br>• **Registry pattern:** decorator jo function ko wrap nahi karta, dict me register karke wahi function wapas deta hai (`@tool`, FastAPI ka `@app.get` isi se; Day 42 me Pydantic se rewrite hoga)<br>• *Ab samajh aayega:* `@property`, `@classmethod`, `@dataclass`, FastAPI ka `@app.get` | `@timer`, `@retry(times=3)`, `@log_calls` | `@retry` ek flaky `FakeLLM.call()` par (LLM API retry ka base); `@audit_log` jo patient record access ka trail rakhe |
| **Day 7** | **Modules, Exceptions & File I/O** | • Modules & packages, `__name__ == "__main__"`<br>• absolute/relative imports, `__init__.py`<br>• exceptions: `try/except/else/finally`, `raise`, custom exceptions, exception chaining<br>• file I/O with `with` (`with` ka sirf idea, poora context manager Phase 4 me) | CLI jo text file padhe, errors handle kare, stats print kare | Synthetic lab-results file padhna, kharab lines par custom `InvalidLabValueError` |
| **Day 8** | **Type Hints + Revision** | • `list[int]`, `dict[str, Any]`, `X \| None`, `Literal`, `TypedDict`, `Callable`, generics basics<br>• *kyun:* Pydantic, FastAPI, LLM structured output sab inhi par chalte hain<br>• Phase 1 ka revision | Pichle saare code ko type-annotate karo, `mypy --strict` pass karao | `TypedDict` `Message` (`role: Literal["user","assistant","system"]`), `Callable` tool signatures |

### Order me kya badla (original se)
- **Day 6 naya hai.** Closures aur LEGB pehle Phase 2 (Day 18) me the; ab yahin aaye kyunki decorators ko inki zaroorat hai. Phase 2 ka scope-wala din is wajah se hat jaata hai.
- Original Day 6 (Modules/Exceptions) Day 7 bana, Type Hints Day 8.
- `@property`, `@classmethod`, `@dataclass` OOP me tab aayenge jab decorators pehle samjhe ho chuke honge.
- Day 4 me `sorted(key=...)` ke saath `lambda` chhoti si dikh sakti hai; lambda ka poora detail Day 5 me.

### Phase 1 projects
- **#2 File stats CLI** (Day 7): errors handle karta hua text/lab-results file reader.
- **#3 Decorator toolkit** (Day 6): `@timer`, `@retry`, `@log_calls`, `@audit_log`, jo aage Phase 8 ke LLM calls par kaam aayenge.

### Phase 1 ka evaluation (Phase 2 shuru karne se pehle)
1. `"1" + 1` Python me error kyun deta hai aur JS me kyun nahi?
2. `def f(x, items=[])` me bug kya hai aur kaise fix karte ho?
3. `@decorator` ka bina `@` wala equivalent kya hai? `functools.wraps` kyun lagate hain?
4. Closure kya hai, `nonlocal` kab chahiye, aur loop me lambdas ka late-binding bug kya hai?
5. `X | None` aur `Literal["user", "assistant"]` kab use karte ho?
6. Ek decorator likho jo kisi function ko 3 baar retry kare. Ek custom exception banao aur use `raise ... from` se chain karo.

---

---

## Phase 2: Python Internals (Day 9-15)

*Original 13 din se compress hoke 7. Rule: jo internals AI/backend kaam me bugs ya performance se judte hain wo rakhe, baaki "jab zaroorat pade tab padho" list me.*

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 9** | **CPython Architecture + Bytecode** *(orig Day 8+9)* | • CPython vs PyPy vs Jython (ek line me)<br>• compile pipeline: source → tokens → AST → bytecode → PVM<br>• `ast` module, `compile()`, `.pyc` & `__pycache__`<br>• `dis`, stack-based VM, common opcodes (`LOAD_FAST`, `LOAD_GLOBAL`, `BINARY_OP`, `CALL`)<br>• local variable global se fast kyun hai | `ast.dump()` se ek function ka tree print karo; do loop versions ka `dis` + `timeit` compare | Chhota `classify_blood_pressure` function ka bytecode |
| **Day 10** | **Everything is an Object + Names vs Objects** *(orig Day 10+11)* | • `PyObject` (refcount, type, value) ka concept, `id()`, `type()`, `type(type)`<br>• `is` vs `==`<br>• assignment = binding, aliasing<br>• mutable vs immutable, shallow vs deep copy (`copy`)<br>• argument passing ("pass by object reference") | Functions/classes/modules sab objects hain, prove karo; aliasing/mutation wale 5 "bug dhundho" puzzles | Do encounters ne ek hi patient record dict share kar liya, ek ka edit doosre me dikha (copy bug) |
| **Day 11** | **Memory & Interning** *(orig Day 12+13)* | • Python ka private heap, object overhead, `sys.getsizeof`<br>• `pymalloc` arenas → pools → blocks (diagram level)<br>• `tracemalloc` intro<br>• small int cache (-5 se 256), string interning, `sys.intern`, constant folding<br>• `a is b` kabhi True kabhi False kyun | Alag-alag objects ka size napo; `tracemalloc` se script ki memory track; `is` experiments explain | 100,000 synthetic records ki list ka memory (dict vs tuple vs class) |
| **Day 12** | **Reference Counting + Garbage Collector** *(orig Day 14+15)* | • incref/decref, `sys.getrefcount`, `del` ka asli matlab, `__del__`<br>• `weakref`<br>• circular references, generational GC, `gc.get_threshold`, `gc.collect`<br>• memory leak debugging (`tracemalloc`)<br>• *naye versions me GC design badal raha hai, apne version ke docs dekho* | Refcount track karo; cycle banao, GC on/off karke dekho; `weakref` cache banao; leak pakdo | Patient record cache jo memory leak karta hai, `weakref` se fix |
| **Day 13** | **List, Dict & Set Internals** *(orig Day 16+17)* | • list: dynamic array, over-allocation, amortized O(1) append, list vs tuple memory<br>• dict/set: hash table, `hash()`, `__hash__`/`__eq__`, compact dict (insertion order kyun)<br>• keys hashable kyun, time complexity table | `getsizeof` se list growth dekho; custom class ko dict key banao aur hash todo | Patient ID/MRN ko dict key banana; kyun `list` key nahi ban sakti |
| **Day 14** | **Frames, Iterators & Generators** *(orig Day 19)* | • frame objects, call stack, recursion limit, `inspect`<br>• iterator protocol (`__iter__`, `__next__`)<br>• generators: frame suspend kaise hota hai, `yield`, `send`, `yield from` (halka) | 1GB file ko generator pipeline se line-by-line process karo | Bahut badi synthetic claims file ka generator pipeline; LLM token streaming ka base |
| **Day 15** | **GIL, Profiling + Revision** *(orig Day 20)* | • GIL: kya hai, kyun hai<br>• CPU-bound vs IO-bound par asar, free-threaded build (3.13+)<br>• `cProfile`, `timeit`<br>• Phase 2 ka revision | Same task: threads vs processes benchmark | IO-bound `FakeLLM` calls (threads/async ka fayda) vs CPU-bound parsing |

### Kya hata ya halka kiya (jab zaroorat pade tab padho)
- **Day 18 (Scope/LEGB/closures)**: Phase 1 ke Day 6 me chala gaya.
- pymalloc ki detail (sirf diagram), C-level `PyObject` layout, GC thresholds ki gehri tuning, `yield from` ki depth.
- Descriptors/metaclass: OOP phase me sirf `@property` ke andar kaise kaam karta hai wala hissa.

### Dhyan dene wali baat
Day 10 me "classes bhi objects hain" aata hai jabki classes OOP (Phase 3) me aayengi. Yahan sirf `type()` se dikhake chhod denge.

### Phase 2 ka evaluation (Phase 3 shuru karne se pehle)
1. Python code ka source se output tak ka pipeline batao (tokens, AST, bytecode, PVM).
2. `a = b` ke baad `a is b` kyun True hota hai? Aliasing bug ka ek example do.
3. `x = 256; y = 256; x is y` aur `x = 257` wale case me farak kyun?
4. Refcount aur GC me kya farak hai? Cycle kab GC ke bina nahi marti?
5. List ka `append` amortized O(1) kyun hai? Dict me `list` key kyun nahi chalti?
6. Generator memory kyun bachata hai? GIL kab asar karta hai aur kab nahi?

---

---

## Phase 2B: SQL + SQLite Bridge (Day 16) *(naya, DB thread ki shuruaat)*

*Ek din. Python ke saath database ka basic: DB-API, CRUD, parameterized queries, transactions, chhote joins. `sqlite3` Python ke saath built-in aata hai, server nahi chahiye, isliye Docker se pehle yahi. MySQL/Postgres Day 47 me, MongoDB Day 58 me. Is din ke baad Phase 3, 4, 5, 6 me kuch din me chhote "DB corner" aate hain (15-20 min).*

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 16** | **SQL + SQLite (DB-API)** *(naya din, DB thread #1)* | • DB-API 2.0 (PEP 249): `connect` → `cursor` → `execute` → `fetch*` → `commit`/`close` (PHP PDO se compare)<br>• `sqlite3`: in-memory vs file DB, SQLite ke loose types, `PRAGMA foreign_keys`<br>• CRUD: `CREATE TABLE`, `INSERT`/`executemany`, `SELECT ... WHERE`, `UPDATE`, `DELETE`<br>• **parameterized queries** (`?` / named) aur **SQL injection** (Day 3 ke f-string warning ka jawab)<br>• transactions: `commit`/`rollback`, `with con:`<br>• joins: `INNER JOIN`, `LEFT JOIN`, `GROUP BY`/`HAVING`, aggregates; index aur `EXPLAIN QUERY PLAN`<br>• `row_factory` (`sqlite3.Row`), cursor par iterate karna (Day 14 ke generator se link) | Synthetic clinic DB (`patients`, `encounters`, `claims`): CRUD script + 3 join queries | Payer-wise denied claims ki ginti (`claims` JOIN `encounters` JOIN `patients`); `WHERE mrn = ?` vs injection string ka farak |

### DB thread (poore roadmap me)
- **Day 16** SQLite (CRUD + joins), **Day 47** PostgreSQL + MySQL, **Day 58** MongoDB.
- Beech me 19 "DB corner" (har ek 15-20 min, row ke Subtopics me **DB corner:** likha hai): Day 17, 21, 22, 23, 24, 27, 33, 36, 53, 60, 63, 65, 72, 73, 77, 81, 83, 90, 92.
- Har DB me CRUD aur chhote joins; admin, replication, sharding, tuning is roadmap me nahi (system design roadmap me).
- Data hamesha synthetic; DB me real PHI kabhi nahi.

### Phase 2B ka evaluation
1. DB-API ke 5 steps likho. `commit` na karo to kya hota hai?
2. f-string se SQL banana kyun galat hai? Parameterized query injection kaise rokti hai?
3. `INNER JOIN` aur `LEFT JOIN` me farak ek example se batao (jaise bina encounter wale patients).
4. Index kab madad karta hai? `EXPLAIN QUERY PLAN` me kya dekhte ho?

---

---

## Phase 3: OOP (Day 17-21)

*Original 8 din se compress hoke 5. Decorators aur internals pehle ho chuke hain, isliye `@property`, `@classmethod`, `@dataclass` "magic" nahi lagenge. Pichhle discussion ke hisaab se: 1 din syntax, phir 4 pillars.*

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 17** | **OOP Syntax + Dataclasses** | • `class`, `__init__` vs `__new__` (idea), `self`<br>• instance vs class attributes, `__dict__`, attribute lookup order<br>• instance / class / static methods, alternative constructors (`from_dict`)<br>• `__repr__` / `__str__`<br>• `@dataclass` (`field`, `frozen`, `slots=True`), `Enum`, `NamedTuple` (halka)<br>• *kyun:* Pydantic/FastAPI isi soch par bane hain<br>• **DB corner:** (SQLite) DB row se `Patient` dataclass banana (`from_row`, `sqlite3.Row`); Day 16 ka schema use karo | `Message` (role, content) class + `from_dict()`/`to_dict()`, phir same cheez `@dataclass` se | `Patient`, `Encounter` dataclasses (synthetic); `Message` chat object |
| **Day 18** | **Encapsulation** | • `_x` aur `__x` ka asli matlab (name mangling, real private nahi hota)<br>• `@property` getter/setter, validation<br>• `@property` andar se kaise kaam karta hai (descriptor ka halka idea)<br>• `__slots__` (ek paragraph, memory link) | Validated `Vitals` class (heart rate, BP range check) property ke saath | `Vitals` validation, PHI field (MRN) ko accidentally print hone se bachana |
| **Day 19** | **Inheritance + Composition** | • inheritance, `super()`, method overriding<br>• MRO ka basic idea, multiple inheritance (halka), mixins<br>• **composition vs inheritance** (AI apps me composition zyada)<br>• `isinstance`, `issubclass` | `LoggingMixin`, `RetryMixin` banao; ek `Agent` class jo LLM client + tools + memory ko *hold* kare (composition) | Document types (lab report, discharge summary) me inheritance; `Agent` me composition |
| **Day 20** | **Polymorphism, Dunder Methods & Protocols** | • duck typing<br>• dunder methods: comparison, `__len__`, `__getitem__`, `__iter__`, `__contains__`, `__call__`, `__enter__`/`__exit__` (idea), operator overloading<br>• `typing.Protocol` | `Conversation` class jo list ki tarah behave kare (`len`, `[]`, `for`, `in`) | `Conversation` messages store kare; `PayerRule` objects ek hi `.check()` interface se |
| **Day 21** | **Abstraction + Mini Project** | • `ABC`, `@abstractmethod`<br>• abstract class vs Protocol kab kya<br>• Strategy pattern<br>• `__init_subclass__` (ek chhota registry example)<br>• Phase 3 ka revision<br>• **DB corner:** (SQLite) `PatientRepository` ABC + `InMemoryRepo` aur `SqliteRepo` (Strategy pattern, CRUD); ek hi client code dono par chale | **Mini project #4:** `LLMProvider` ABC + `FakeOpenAI`, `FakeClaude` implementations, ek hi client code dono par chale | `LLMProvider` (real AI apps me yahi pattern hai); `FakeLLM` jo testing ke liye kaam aaye |

### Pillar order par note
Tumne order bataya tha abstraction → encapsulation → inheritance → polymorphism. Maine **encapsulation → inheritance → polymorphism → abstraction** rakha, kyunki abstraction (ABC, interface) samajhne ke liye inheritance aur polymorphism pehle aana behtar hai. Agar tumhe apna order chahiye to bolo, badal denge.

### Kya hata ya halka kiya (jab zaroorat pade tab padho)
- Metaclasses aur `type()` se dynamic class, descriptors ki gehri detail (`__get__`/`__set__`, mini Pydantic).
- MRO ke C3 linearization ke edge cases, deep multiple inheritance.
- Design patterns ke alag din: factory/registry/DI ka Phase 7 (FastAPI `Depends`) me natural aayenge.

### Phase 3 ka evaluation (Phase 4 shuru karne se pehle)
1. `@dataclass` kya generate karta hai? `frozen=True` aur `slots=True` kab kaam aate hain?
2. `_x` aur `__x` me kya farak hai? Python me koi cheez sach me private kyun nahi hoti?
3. Composition vs inheritance: ek `Agent` class ke liye kaun sa aur kyun?
4. Duck typing aur `Protocol` me kya relation hai? `ABC` kab chunoge aur `Protocol` kab?
5. `LLMProvider` ABC me abstract method na likha ho to kya hoga?
6. `__call__`, `__len__`, `__getitem__` dunder methods ek example me dikhao.

---

---

## Phase 4: Pythonic Code + Standard Library (Day 22-28)

*7 din hi rahe. Decorators ab Phase 1 me ho chuke hain, isliye Day 22 sirf context managers ka. Ye phase wo stdlib deta hai jo har AI backend me roz use hota hai.*

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 22** | **Context Managers** | • `with` ka poora protocol (`__enter__`/`__exit__`)<br>• `contextlib.contextmanager` (generator se, Day 14 yaad karo)<br>• `contextlib.suppress`, `ExitStack` (halka)<br>• resource cleanup, exceptions ka behaviour<br>• **DB corner:** fake `db_transaction()` ki jagah asli SQLite transaction (`commit`/`rollback`, `with con:`) | `@contextmanager` se `timer()` aur `db_transaction()`-jaisa fake transaction; class-based version bhi | Patient record "open" hone par audit entry (enter) aur band hone par (exit) |
| **Day 23** | **collections, itertools, functools** | • `collections`: `Counter`, `defaultdict`, `deque`, `ChainMap`<br>• `itertools`: `chain`, `islice`, `groupby`, `batched`<br>• `functools`: `lru_cache`, `cache`, `partial`, `reduce`<br>• **DB corner:** `executemany` + `itertools.batched` se bulk insert; `groupby` vs SQL `GROUP BY` | 1000 texts ko 100-100 ke batches me todo | Embedding API batching; claims ko payer ke hisaab se `groupby`; `lru_cache` se repeated lookup (code-set) |
| **Day 24** | **Files & Data Formats** | • `pathlib`, `os`, `shutil`, `glob`, `tempfile`<br>• `json`, `csv`<br>• JSONL format (AI datasets me common)<br>• **DB corner:** JSONL ko SQLite table me import karna aur wapas export | Folder ke saare `.txt` files → ek JSONL dataset | Synthetic clinical notes folder → JSONL |
| **Day 25** | **Regex, Datetime & Hashing** | • `re` (regex)<br>• `datetime`, `zoneinfo`<br>• `uuid`<br>• `hashlib` (content hash se embedding cache)<br>• `base64` (images LLM ko bhejna)<br>• **PII/PHI redaction "firewall" ka idea**: LLM ko jaane wale input aur aane wale output, dono par check | Text cleaner: emails/phones/IDs mask karo (PII redaction) | PHI redaction (phone, email, SSN-jaisa pattern, MRN) synthetic notes par; content hash se cache key |
| **Day 26** | **Logging, CLI & Config** | • `logging` properly (levels, handlers, formatters, structured/JSON logs)<br>• `argparse` / `typer` CLI<br>• `subprocess`<br>• `os.environ` + `python-dotenv` (API keys) | **Mini project #5:** Dataset builder CLI (folder → JSONL) with logging + `.env` config | Logs me PHI kabhi nahi, sirf IDs; *observability thread yahin se shuru* |
| **Day 27** | **Testing with pytest** | • fixtures, `parametrize`, `unittest.mock` (LLM calls ko mock karna)<br>• coverage<br>• tests jo network par nirbhar nahi<br>• **DB corner:** in-memory SQLite (`:memory:`) fixture, har test ke liye fresh DB | Phase 3 ke code ke tests, `FakeLLM` ke saath | `LLMProvider` ke tests, PII redactor ke edge-case tests |
| **Day 28** | **HTTP Clients + Revision** | • `requests` vs `httpx`<br>• timeouts, retries (`tenacity`), status handling, rate limits (429)<br>• Phase 4 ka revision | Public API ko retry + timeout ke saath call karo | Phase 1 ke `@retry` ko `tenacity` se compare; public medical API (jaise openFDA) par sawaal |

### Order me kya badla (original se)
- Original Day 29 (Decorators + Context Managers) me se decorators Phase 1 Day 6 me chale gaye; yahan sirf context managers bache.
- Baaki din original Day 30-35 jaise hi hain, naye numbering me. Testing aur HTTP clients waise hi rahe.

### Phase 4 ka evaluation (Phase 5 shuru karne se pehle)
1. `with` ke andar exception aaye to `__exit__` me kya hota hai? `@contextmanager` me ye kaise dikhta hai?
2. `defaultdict` aur `Counter` kab use karoge? `itertools.batched` aur `groupby` ek example me dikhao.
3. JSON aur JSONL me farak? JSONL AI datasets me kyun common hai?
4. Ek regex likho jo phone number mask kare. Ye regex kab galat positive de sakta hai?
5. Logs me PHI kyun nahi likhte? Structured logging ka fayda kya hai?
6. Ek external LLM call ko test me mock kaise karte ho, aur kyun?
7. Retry me timeout, backoff aur 429 ka kya role hai?

---

---

## Phase 5: Concurrency & Async (Day 29-33)

*LLM apps 90% IO-bound hote hain, isliye async sabse zaroori skill hai. 5 din hi rahe, content original jaisa; sirf numbering aur hooks naye hain. Generators (Day 14) aur context managers (Day 22) ab pehle ho chuke hain, isliye async generators aur async context managers seedhe samajh aayenge.*

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 29** | **Threading** | • IO-bound vs CPU-bound<br>• `threading`, `ThreadPoolExecutor`<br>• race condition, `Lock` | 20 URLs parallel fetch | 20 synthetic "payer eligibility" endpoints ko parallel call karna |
| **Day 30** | **Multiprocessing** | • `multiprocessing`, `ProcessPoolExecutor`<br>• kab kya use karein<br>• GIL revisit (Day 15) | CPU-heavy task processes se fast karo | CPU-heavy parsing (bade synthetic claims files) processes se |
| **Day 31** | **asyncio Basics** | • event loop (Node.js event loop se compare!)<br>• coroutines, `async/await`<br>• tasks, `gather`, `asyncio.run` | Day 29 ka async version | Wahi 20 endpoints, ab async se |
| **Day 32** | **asyncio Advanced + Mini Project** | • `Semaphore` (LLM rate limiting)<br>• timeouts, `TaskGroup`, cancellation<br>• async generators & `async for` (token streaming)<br>• async context managers<br>• **sequential calls slow kyun; independent tasks parallel, dependent tasks sequence me (DAG jaisi soch) `gather`/`TaskGroup` se** | **Mini project #6:** 50 prompts concurrently, max 5 ek saath (`FakeLLM`), retry + timeout ke saath | 50 synthetic clinical notes "summarize" (stub) concurrently |
| **Day 33** | **Async I/O Patterns + Revision** | • `httpx.AsyncClient`, `aiofiles`<br>• async ke pitfalls (async me blocking call)<br>• `asyncio.Queue` producer-consumer<br>• Phase 5 ka revision<br>• **DB corner:** `aiosqlite`; async function ke andar sync `sqlite3` call ka blocking pitfall | Async pipeline: fetch → clean → "summarize" (stub) | Notes fetch → PHI redaction (Day 25 ka code) → summarize stub |

### Dhyan dene wali baat
- `async def` ke andar blocking call (jaise sync `requests`) ka pitfall yahan sirf basic level par; **FastAPI ke andar iska poora case** Phase 7 ke "AI-specific #1" din me aayega.

### Phase 5 ka evaluation (Phase 6 shuru karne se pehle)
1. IO-bound aur CPU-bound me threads, processes aur async me se kya chunoge aur kyun?
2. Node ka event loop aur Python ka `asyncio` loop me kya similarity aur farak hai?
3. `gather` aur `TaskGroup` me kya farak? Ek task fail ho to kya hota hai?
4. `Semaphore` kyun chahiye jab 50 LLM calls ek saath bhejni hain?
5. `async def` me `time.sleep()` ya sync `requests.get()` call karne se kya hota hai?
6. Async generator token streaming me kaise kaam aata hai?
7. 5 LLM/tool calls me se 3 independent hain: unhe kaise chalaoge aur dependent wale ko kaise? Sequential kyun slow hai?

---

---

## Phase 6: Data Essentials for AI (Day 34-39)

*Sirf utna jitna GenAI me lagta hai, pura data science nahi. Content original jaisa, 6 din. Ye phase RAG (Phase 9) aur capstone ki neev hai: vectors, document parsing aur chunking.*

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 34** | **NumPy Basics** | • `ndarray` vs list (contiguous memory, Day 13 ka internals link)<br>• dtype, shape, reshape<br>• broadcasting, vectorization | Loop vs NumPy speed comparison | Lab values ke bade array par vectorized normalization |
| **Day 35** | **NumPy for AI (Vectors)** | • vectors, dot product, norm (L2), matrix multiplication (*embeddings ka poora math yahi hai*)<br>• cosine similarity aur **Euclidean (L2) distance**<br>• **normalization (unit vectors): normalize karne par dot product == cosine similarity**<br>• **cosine vs dot product vs L2: kab kaun sa metric**<br>• **query vs poori matrix ek matmul me** (batch similarity)<br>• **top-k nikalna: `argsort` vs `argpartition`**<br>• exact (brute-force) search ki cost O(N·d), curse of dimensionality (idea) | Cosine similarity search from scratch + top-k; prove karo ki normalize ke baad dot == cosine | Chhote "embedding-jaise" vectors par synthetic clinical notes ki similarity search |
| **Day 36** | **Pandas Basics** | • Series, DataFrame<br>• `read_csv/excel/json`<br>• filter, select, `groupby`, `merge`, `apply`<br>• **DB corner:** `read_sql` / `to_sql`; `merge` ko SQL JOIN se, `groupby` ko `GROUP BY` se compare karo | Messy CSV clean karo | Synthetic claims CSV (galat dates, duplicate rows, missing payer) clean karna |
| **Day 37** | **Pandas for AI + Matplotlib** | • text cleaning, dedupe, JSONL export, eval results analysis<br>• Matplotlib basics (line, bar, hist) | LLM eval results ka chart | Extraction accuracy ka chart (*evals thread ki pehli jhalak*) |
| **Day 38** | **Document Parsing & Scraping** | • PDF (`pymupdf`), DOCX (`python-docx`), HTML (`BeautifulSoup`)<br>• scraping (`httpx` + bs4), `playwright` intro<br>• **OCR**: digital vs scanned PDF kaise pehchanein; scanned ke liye Tesseract ya multimodal LLM se text | URL / PDF → clean text extractor | Synthetic discharge summary PDF aur insurance policy PDF se text nikalna |
| **Day 39** | **Tokens, Chunking + Mini Project** | • tokens ka concept (`tiktoken`)<br>• chunking strategies: fixed, recursive, heading-based, overlap | **Mini project #7:** Document ingestion pipeline (PDF → clean text → chunks) with tests (*RAG ki pehli eent*) | Policy document ko heading-based chunks me todna; token count ka cost se link |

### Dhyan dene wali baat
- **Pandas** tumhare liye halka rakha ja sakta hai (zyada importance NumPy aur chunking ki hai). Agar tum chaho to Day 36-37 compress hokar ek din ban sakte hain.
- **Optional Module P (predictive ML, scikit-learn)** ab bhi optional hai aur is roadmap ka hissa nahi (hum ML/research track nahi chal rahe). Baad me chaho to alag se add kar sakte hain.

### Phase 6 ka evaluation (Phase 7 shuru karne se pehle)
1. NumPy array list se tez kyun hai? Broadcasting ka ek example do.
2. Cosine similarity kya naapti hai? Dot product aur cosine me farak?
3. `groupby` aur `merge` ek example me dikhao.
4. PDF se text nikalte waqt kaunsi problems aati hain (tables, scanned PDF)?
5. Token kya hai aur character count se kyun alag hai? Cost aur context limit se kya link hai?
6. Chunking me overlap kyun rakhte hain? Heading-based chunking kab fixed-size se behtar hai?
7. Vectors ko normalize karne par dot product aur cosine similarity same kyun ho jaate hain? Cosine, dot aur L2 me kab kya chunoge?
8. 1 million vectors me top-5 kaise nikalte ho (`argsort` vs `argpartition`)? Brute-force ki cost kya hai?

---

---

## Phase 7: Backend with FastAPI (Day 40-61)

*AI ko API banakar serve karna. 22 din: 19 (decided) + 1 OTel + 2 DB (Postgres/MySQL, MongoDB). Order dependency ke hisaab se: Docker DB aur Redis se pehle, AI-specific #2 Redis ke baad (rate limiting Redis par banti hai). Ye phase Foundation aur FDE dono ka hissa hai.*

**Running project (har din ek hi service badhegi):** "Clinical Encounters & Claims API" (synthetic data). Phase ke end me ye **mini project #8** ban jaata hai.

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 40** | **Pydantic 1: Basics** | • `BaseModel`, types, `Field`<br>• validation errors padhna<br>• nested models, optional fields, defaults | Pydantic models: `Patient`, `LabResult` | Lab value ka unit/range validation |
| **Day 41** | **Pydantic 2: Validators & Schema** | • `field_validator`, `model_validator`<br>• serialization (`model_dump`, `model_dump_json`)<br>• `model_json_schema()` (*LLM tools isi se bante hain*) | Phase 3 ke `Message`/Phase 1 ke `@tool` idea ko Pydantic se jodo | `PriorAuthRequest` model + uska JSON schema |
| **Day 42** | **Pydantic 3: Settings & Advanced** | • `pydantic-settings` (`.env`)<br>• discriminated unions, `TypeAdapter`<br>• Day 6 ke registry-wale `@tool` ko (Day 8 ke type hints ke saath) Pydantic se rewrite | `@tool` decorator jo function ko register kare aur type hints/Pydantic se JSON schema banaye (*Phase 10 agents isi par chalenge*) | Tools: `lookup_eligibility`, `get_policy_rule` ke schemas |
| **Day 43** | **FastAPI Basics** | • ASGI vs WSGI, `uvicorn`<br>• routing, path/query params, request body, `response_model`, status codes<br>• `/docs` | Encounter notes CRUD (in-memory) | `POST /encounters`, `GET /encounters/{id}` |
| **Day 44** | **Dependency Injection & Structure** | • `Depends`, `APIRouter`<br>• project structure, settings<br>• lifespan events | Notes app ko proper structure me todo | `get_current_clinic` dependency (tenant) |
| **Day 45** | **Docker 1: Basics** | • images vs containers<br>• `Dockerfile` (uv ke saath)<br>• `docker run`, ports, env vars | FastAPI app ko container me chalao | App ka image, health endpoint |
| **Day 46** | **Docker 2: Compose** | • `docker-compose` (app + postgres)<br>• service networking | Ek command se app + Postgres up | `docker compose up` se API + DB |
| **Day 47** | **PostgreSQL + MySQL (Docker Compose, CRUD + Joins)** *(naya din, DB thread #2)* | • Compose me `postgres` aur `mysql` services (Day 46 ke compose me add)<br>• `psycopg` (v3): connection, cursor, `%s` params, transaction (`with conn`), `RETURNING`<br>• `pymysql` (ya `mysql-connector-python`): wahi CRUD, `AUTO_INCREMENT`<br>• **Day 16 ka same schema/CRUD teeno DB me**; farak ka table: types, auto-id, `LIMIT`, upsert (`ON CONFLICT` vs `ON DUPLICATE KEY UPDATE`), quoting, case sensitivity<br>• joins + `GROUP BY` wahi queries; Postgres `JSONB` ka ek chhota example<br>• connection pooling ka idea (har request par naya connection kyun nahi)<br>• *kyun:* capstone Postgres par chalta hai; clients ke legacy systems aksar MySQL par (Day 90) | Day 16 ki clinic DB (`patients`, `encounters`, `claims`) Postgres aur MySQL dono par chalao; "same CRUD, 3 DB" ka comparison table likho | Synthetic `claims`/`denials` par payer-wise denial count (JOIN + GROUP BY); parameterized query vs injection string |
| **Day 48** | **Database (SQLAlchemy + Alembic)** | • SQLAlchemy 2.0 (async)<br>• models, sessions, relationships<br>• Alembic migrations, Postgres<br>• *Day 47 ke raw SQL/DB-API ke baad:* ORM kya bachata hai aur kya chhupata hai (ek query ka SQL `echo=True` se dekho) | Encounters/claims Postgres me | `claims` aur `denials` tables (synthetic) |
| **Day 49** | **Authentication** | • API key auth (B2B/FDE me common)<br>• JWT, password hashing, OAuth2 password flow<br>• CORS | Login + protected routes | Clinic-wise API key, har tenant ka data alag |
| **Day 50** | **Middleware, Errors & Uploads** | • error handlers, middleware, request IDs, logging<br>• `BackgroundTasks`<br>• file upload | PDF upload endpoint | Clinical PDF upload (*RAG ke liye*), logs me PHI nahi |
| **Day 51** | **Streaming (SSE, WebSockets)** | • `StreamingResponse`, Server-Sent Events, WebSockets | Fake token-streaming endpoint + simple HTML client | `FakeLLM` token stream (async generator, Day 32) |
| **Day 52** | **AI-specific #1: LLM Calls in FastAPI** | • `async def` me blocking call ka pitfall (event loop jam)<br>• `httpx.AsyncClient`, timeouts, retries<br>• client disconnect par LLM call cancel | Endpoint jo `FakeLLM` ko slow/flaky banake call kare, timeout + cancel ke saath | Summarize-note endpoint jo client band hone par call rok de |
| **Day 53** | **Testing FastAPI** | • `TestClient`, async tests<br>• dependency overrides, DB fixtures<br>• LLM ko mock karna<br>• **DB corner:** Postgres test fixtures (har test ke baad rollback), SQLite in-memory se farak | Poori app ke tests | `FakeLLM` override karke endpoint tests |
| **Day 54** | **OTel Basics** | • traces, spans, metrics, logs<br>• context propagation<br>• FastAPI auto-instrumentation, OTLP exporter | App ko instrument karo, ek local backend (jaise Jaeger) me traces dekho | Ek request ka DB + (fake) LLM span |
| **Day 55** | **Redis 1: Basics & Caching** | • Redis data types, TTL<br>• caching patterns, cache invalidation (idea)<br>• Redis ko Docker compose me | Eligibility-lookup ka response cache | Same eligibility query dobara aaye to cache hit |
| **Day 56** | **Redis 2: Queues & Background Jobs** | • pub/sub (idea)<br>• task queues (ARQ/Celery)<br>• async ingestion job | Document ingestion ko queue par daalo | Upload → queue → worker (Phase 6 ka chunker) |
| **Day 57** | **Redis 3: With FastAPI** | • job status, retry/dead-letter<br>• idempotency keys<br>• Redis testing | Job status endpoint + failed job retry | Ek hi upload do baar na process ho |
| **Day 58** | **MongoDB (pymongo): Document DB Basics** *(naya din, DB thread #3)* | • Compose me `mongo` service; `pymongo` (sync). Async driver ka status/naam badalta rehta hai, current docs dekho<br>• document model (BSON, `_id`/ObjectId), collections vs tables, flexible schema<br>• CRUD: `insert_one/many`, `find` (filter + projection), `update_one` (`$set`, `$inc`, `$push`), `delete_one`, upsert<br>• indexes; **joins: `$lookup`** (aggregation pipeline); embedding vs referencing ka decision<br>• Redis (key-value) vs MongoDB (document) vs Postgres (relational): kab kya<br>• Pydantic model ↔ document (Day 40-42) | LLM call logs aur chat conversations ko Mongo me store karo; ek `$lookup` jo conversation ko clinic document se jode | `FakeLLM` ke request/response logs, extracted JSON (flexible schema), per-case conversation document (synthetic, PHI nahi) |
| **Day 59** | **AI-specific #2: Guardrails for APIs** | • rate limiting (Redis par)<br>• token/cost budget guard (per API key)<br>• webhooks: signature (HMAC), retry, idempotency | Per-clinic rate limit + daily token budget + ek webhook receiver | Payer/clearinghouse callback webhook (synthetic) |
| **Day 60** | **Docker 3: Production Config** | • volumes, networks<br>• healthchecks<br>• env/secrets handling<br>• **DB corner:** Compose me Postgres + Redis, DB data ke liye volumes; MySQL/MongoDB optional profiles | Compose me app + Postgres + Redis, healthchecks ke saath | Secrets repo me nahi, `.env` se |
| **Day 61** | **Docker 4: Deploy + Mini Project #8** | • multi-stage build, non-root user, image size<br>• ek cloud par deploy (free/cheap tier)<br>• Phase 7 ka revision | **Mini project #8:** Clinical Encounters & Claims API, poora stack Docker se up, ek live URL | README + architecture diagram + `docker compose up` instructions |

### Order me kya badla (original se)
- Pydantic 1 din se 3 din. Docker 1 din se 4 din (2 DB se pehle, 2 end me). Redis 1 din se 3 din.
- Docker DB se pehle, kyunki DB wale din Postgres Docker me chalta hai.
- Naye din: **AI-specific #1 (Day 52)**, **AI-specific #2 (Day 59)**, **OTel basics (Day 54)**.
- DB + Auth ek-ek din me compact rakhe hain (kam general-backend, zyada AI-focused). **Update:** DB basics ke liye alag din jode: Day 47 (Postgres + MySQL, raw SQL) aur Day 58 (MongoDB), taaki Day 48 sirf SQLAlchemy/Alembic rahe.
- Day 16 (SQLite) pehle ho chuka hota hai, isliye Day 47 me wahi schema/CRUD teen DB par chalate hain.

### Dhyan dene wali baat
- **OTel** yahan sirf basics hai; LLM/agent tracing Phase 10 me, Collector + dashboards Phase 11 me.
- Cloud deploy ke liye free/cheap tier chuno aur **koi real secret ya real data kabhi mat daalo**.
- Phase 7 poora Foundation + FDE dono ka hai (Docker, Redis, Auth, webhooks FDE me roz kaam aate hain).

### Phase 7 ka evaluation (Phase 8 shuru karne se pehle)
1. `Field` aur `field_validator` ka farak? `model_json_schema()` LLM tool me kaise kaam aata hai?
2. `Depends` kya karta hai aur testing me `dependency_overrides` kyun kaam aata hai?
3. Docker image aur container me farak? Compose ka fayda?
4. Alembic migration kyun chahiye? Async SQLAlchemy session kaise manage karte ho?
5. API key aur JWT me kab kya chunoge? Multi-tenant data leak kaise rokte ho?
6. SSE aur WebSocket me kab kya? `async def` me blocking call ka kya nuksan hai?
7. OTel me trace, span aur metric me farak?
8. Redis cache, queue aur rate limiter ek-ek line me samjhao. Idempotency key kyun chahiye?
9. Webhook ki signature verify kyun karte hain?
10. Multi-stage Docker build ka fayda? Container non-root kyun chalate hain?
11. Postgres, MySQL aur MongoDB me se kab kya chunoge? Parameterized query kyun, aur `$lookup` SQL ke kis cheez jaisa hai?

---

---

## Phase 8: GenAI Foundations (Day 62-70)

*Yahan se real LLM calls shuru. 8 original din + 1 evals-thread din = 9. Udemy course ka GenAI part saath chalao.*

**Rules for this phase**
- Model names/pricing/SDK versions jaldi badalte hain: har baar **current official docs** dekho, lesson me hardcode kiya hua naam purana ho sakta hai.
- **Real PHI kabhi kisi external LLM API ko nahi bhejna.** Synthetic data hi. (Healthcare me real kaam ke liye BAA, data residency, ya local model chahiye hote hain; Day 69 isi par hai.)
- API key/paise na lage to Ollama (local) se bhi chala sakte ho; paid API optional hai.

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 62** | **How LLMs Work** | • tokens, context window, next-token prediction, transformer/attention (intuition level)<br>• temperature, top_p<br>• open vs closed models<br>• pricing | Token counter + cost calculator | Ek clinical note ka token count aur 1000 notes ka cost estimate |
| **Day 63** | **LLM APIs** | • OpenAI SDK + Anthropic SDK<br>• messages format (system/user/assistant)<br>• errors, retries, async client<br>• **har call ka token, latency, cost log karna** (observability thread)<br>• **DB corner:** har call ka token/latency/cost ek table (SQLite/Postgres) me log karo, phir SQL se per-model cost nikalo | Day 21 ka `LLMProvider` ab real APIs ke saath | `OpenAIProvider`, `AnthropicProvider`, `FakeLLM` ek hi interface se |
| **Day 64** | **Prompt Engineering** | • zero/few-shot, roles, delimiters, chain-of-thought<br>• prompt templates (Jinja2)<br>• prompt versioning | Apni prompt library banao | Clinical note summarize prompt ke 3 versions, versioned |
| **Day 65** | **Structured Output** | • JSON mode, Pydantic schemas, `instructor` library<br>• validation + retry<br>• **DB corner:** extracted JSON ko Postgres `JSONB` me vs MongoDB document me rakhna (trade-off) | Unstructured text → Pydantic object | Synthetic discharge summary → `ClinicalSummary` (diagnosis, procedures, dates, codes) |
| **Day 66** | **Streaming Chat & Memory** | • streaming chat, conversation memory (window, summary)<br>• context management | FastAPI SSE chat endpoint with real LLM | Day 51 ke SSE endpoint par real model; "policy Q&A" chat |
| **Day 67** | **Tool / Function Calling** | • JSON schema, tool call loop, parallel tool calls | Day 42 ke `@tool` registry ko LLM se jodo | `lookup_eligibility`, `get_policy_rule` tools (synthetic backends) |
| **Day 68** | **Embeddings** | • kya hain, models, similarity, use cases (search, clustering, classification)<br>• **embedding dimension** (chhota vs bada: storage, speed, quality)<br>• **embedding model chunav** (domain, language, cost; benchmark idea)<br>• **kaun se models normalized vectors dete hain** (isse metric ka chunav badalta hai)<br>• similarity threshold ("kitna similar kaafi hai"), dimension truncation aur quantization (idea)<br>• **multilingual embeddings, language detection** (region/language ke hisaab se retrieval) | 100 FAQs/policy snippets par semantic search (NumPy, Day 35) | Insurance policy snippets par semantic search |
| **Day 69** | **Local & Open Models + Revision** | • Ollama, Hugging Face `transformers` intro<br>• multimodal (image input)<br>• *healthcare me local model kab zaroori hota hai* (data bahar nahi jaana chahiye) | Same app local model ke saath chalao | Wahi summarizer Ollama par, quality/speed/cost ka comparison |
| **Day 70** | **Evals 1: Basics** *(evals thread)* | • golden dataset kyun, kaise banate hain<br>• exact/field-level match, simple pass/fail<br>• LLM-as-judge ka idea (limitations ke saath)<br>• prompt/model compare karna, regression se bachna<br>• pytest me eval chalana | **Mini project #9:** structured extractor + streaming chat + 20-30 examples ka eval set aur score | `ClinicalSummary` extraction ka field-level accuracy (diagnosis sahi? date sahi?) |

### Order me kya badla (original se)
- Original ke references naye numbering me: `LLMProvider` Day 21, `@tool` registry Day 42, SSE Day 51, NumPy cosine Day 35.
- **Day 70 naya hai** (evals thread ki shuruaat), taaki evals Phase 11 tak na taale jaayein.
- Day 63 me token/latency/cost logging jodi; Day 69 me healthcare ke liye local-model wala angle.

### Dhyan dene wali baat
- Real LLM calls me paise lag sakte hain. Chhote prompts, chhota model, aur Ollama option rakho.
- Structured output (Day 65) aur tool calling (Day 67) Phase 9-10 ki neev hain; inhe jaldi mat nikalo.

### Phase 8 ka evaluation (Phase 9 shuru karne se pehle)
1. Token kya hai? Context window bharne par kya hota hai? Temperature kya badalta hai?
2. System, user aur assistant roles ka kaam? Prompt versioning kyun?
3. Structured output me JSON mode aur schema-based (Pydantic) approach me kya farak? Validation fail ho to retry kaise?
4. Tool calling loop ke steps likho. Model khud function nahi chalata, to chalata kaun hai?
5. Embedding kya hai? Do texts ki similarity kaise naapte ho?
6. Healthcare data ke liye local model kab chunoge, hosted API kab?
7. Golden dataset kya hota hai? Prompt badalne par regression kaise pakadte ho?

---

---

## Phase 9: RAG (Day 71-78)

*Apne data par AI. 8 din, original structure jaisa. Ye phase capstone ke "insurance policy RAG" ki seedhi neev hai.*

**Data rule:** sirf synthetic ya public documents: khud ki banayi insurance policy PDFs, public clinical guidelines, drug labels (jaise openFDA). Real patient ya real payer-confidential data nahi.

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 71** | **RAG Architecture** | • ingest → chunk → embed → store → retrieve → generate<br>• RAG vs fine-tuning (kab kya)<br>• RAG ke failure points | **Naive RAG in pure Python** (koi framework nahi), Phase 6 ke chunker aur Phase 8 ke embeddings se | Chhoti synthetic policy par "kya X procedure covered hai?" |
| **Day 72** | **Vector Databases** | • Chroma (local), pgvector, Qdrant<br>• **exact (brute-force) vs approximate (ANN) search: speed vs accuracy (recall) ka trade-off**<br>• HNSW concept (`m`, `ef_search` ka idea), HNSW vs IVFFlat<br>• **pgvector operators: `<->` (L2), `<=>` (cosine distance), `<#>` (negative inner product)**<br>• distance vs similarity (`similarity = 1 - cosine distance`)<br>• metadata filtering<br>• **pre-retrieval ACL filtering**: user jo dekh sakta hai wahi chunks retrieve ho (retrieval se *pehle* filter, baad me nahi; post-filter se leak ya kam results)<br>• **DB corner:** (SQL join) `chunks JOIN documents` + metadata filter + vector search ek hi query me | Day 71 ko pgvector par shift karo (Phase 7 ka Postgres + Docker) | Metadata: payer, plan, policy version, effective date |
| **Day 73** | **Ingestion Pipeline** | • loaders, cleaning, chunking, metadata<br>• hash se dedupe (Day 25)<br>• incremental updates, version handling<br>• **DB corner:** content hash par `UNIQUE` constraint + upsert (`ON CONFLICT`) se dedupe; purane version retire | Folder watcher → auto-ingest | Policy ka naya version aaye to purane chunks replace/retire |
| **Day 74** | **Retrieval Quality** | • hybrid search (BM25 + vector), reranking<br>• query rewriting, multi-query, HyDE<br>• **MMR (diversity: ek jaise chunks na aayein)**, top-k kitna rakhein | Before/after quality compare | Exact codes (CPT/ICD jaise) ke liye BM25 kyun zaroori; vector akela kab fail hota hai |
| **Day 75** | **Grounded Generation** | • citations, grounding prompts<br>• **"I don't know" handling**<br>• context compression | Citations wale answers | Jawab ke saath policy ka section/page; policy me na ho to "nahi mila", guess nahi |
| **Day 76** | **LangChain / LlamaIndex** | • kya dete hain, kab use karein, kab nahi | Same RAG LangChain me, compare karo | Pure-Python version vs framework: code size, control, debugging |
| **Day 77** | **RAG Evaluation** *(evals thread)* | • recall@k, MRR, faithfulness<br>• LLM-as-judge, RAGAS, golden dataset<br>• retrieval aur generation ko alag naapna<br>• **DB corner:** eval runs ek table me rakho, SQL `GROUP BY` se prompt/model-wise score | 30 questions ka eval set + score | Golden Q&A (sahi section kaun sa tha) par retrieval aur answer quality alag |
| **Day 78** | **RAG Project + Revision** | • FastAPI + pgvector + upload + chat with citations | **Mini project #10:** Deploy-ready RAG app | Policy PDF upload → chat with citations, Docker compose se |

### Order me kya badla (original se)
- Sirf numbering aur hooks. Structure wahi rakha, kyunki ye phase already sahi tha.
- Day 77 evals thread ka hissa hai: retrieval aur generation ko **alag** naapna, kyunki RAG me asli failure aksar retrieval me hota hai.

### Dhyan dene wali baat
- Policy documents me **tables aur exceptions** hote hain (Day 38 ke parsing ki problems yahan wapas aayengi). Chunking me heading + table ka dhyan rakho.
- Healthcare ke liye "I don't know" aur citations **optional nahi**, design requirement hain.

### Phase 9 ka evaluation (Phase 10 shuru karne se pehle)
1. RAG ke 6 stage likho. RAG aur fine-tuning me kab kya chunoge?
2. Chunk size chhota ya bada hone ka retrieval par kya asar?
3. HNSW kya hai (ek line me)? Metadata filtering kyun zaroori hai?
4. Hybrid search kab vector search se behtar hai? Reranking kya karta hai?
5. Retrieval fail ho aur generation sahi lage, to kaise pakdoge? recall@k aur faithfulness me farak?
6. Policy ka naya version aaye to purana data kaise handle karoge?
7. LangChain kab use karoge aur kab pure Python?
8. Exact aur ANN search me kya farak? HNSW me `ef_search` badhane par kya hota hai?
9. pgvector me `<->`, `<=>` aur `<#>` kya hain? Distance ko similarity me kaise badalte ho?
10. Embedding dimension chhota ya bada hone ke kya fayde/nuksan hain? Embedding model kaise chunoge?
11. Pre-retrieval aur post-retrieval ACL filtering me kya farak? Post-filter me kya risk hai?

---

---

## Phase 10: Agentic AI (Day 79-88) ⭐

*10 din, original structure + 2 badlaav: (1) tool safety/prompt injection ka primer shuru me (agent ko tools dene se pehle), (2) OTel LLM tracing Day 84 me. Ye capstone ke "claim checklist agent" ki neev hai.*

**Rules for this phase**
- LangGraph, MCP aur Agents SDKs ke APIs jaldi badalte hain: har baar **current official docs** dekho.
- Agent ko jo tool do wo pehle **read-only** rakho. Write/submit actions par human approval zaroori.
- Agent kab **nahi** banana (simple workflow kaafi hota hai), ye bhi seekhna hai.
- Sirf synthetic data; real PHI/payer systems ko kabhi connect nahi karna.

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 79** | **Agent Fundamentals + Tool Safety Primer** | • workflow vs agent, ReAct loop, planning<br>• agent kab NAHI banana<br>• **primer:** prompt injection kya hai, least privilege, tool ko kitni power dena | **Agent loop from scratch** (while loop + tools, koi framework nahi) | Pre-auth checklist ka simple agent loop; clinical note me chhupi instruction ek injection example ki tarah |
| **Day 80** | **Tool Design** | • achhe descriptions, tool errors<br>• idempotency, read-only vs write tools<br>• human-in-the-loop confirmation | File/DB tools with confirmation | `get_policy_rule` (read), `submit_prior_auth` (write, approval ke saath) |
| **Day 81** | **Agent Memory** | • short-term (messages), long-term (vector/DB)<br>• state management, context limits<br>• **DB corner:** long-term memory/conversation state: Postgres rows vs MongoDB documents | Agent jo pichli baatein yaad rakhe | Per-case state (case id ke hisaab se), patient ki personal chat history nahi |
| **Day 82** | **LangGraph Basics** | • state graph, nodes, edges, conditional routing, checkpointing | Research agent | Pre-auth workflow graph: extract → policy check → checklist |
| **Day 83** | **LangGraph Advanced** | • interrupts (human approval), persistence, event streaming<br>• **parallel branches (fan-out/fan-in)**: independent steps parallel, dependent steps sequence me (DAG)<br>• **DB corner:** checkpointer ko SQLite/Postgres me persist karna (LangGraph docs dekho, API badalti rehti hai) | Approval wala workflow | Human reviewer approve kare tab hi draft aage jaaye |
| **Day 84** | **Observability, OTel Tracing & Evals** *(evals + OTel thread)* | • tracing: har LLM call, tool call, retrieval ek span<br>• OTel GenAI semantic conventions, Langfuse/LangSmith ko OTLP se jodna<br>• trajectory evaluation, agent eval datasets | Agent traces dekho aur debug karo; ek trajectory eval | Galat tool call ya extra loop trace me pakadna |
| **Day 85** | **MCP (Model Context Protocol)** | • server/client, tools/resources/prompts<br>• Python me MCP server banana | Apne Postgres DB ka MCP server | Synthetic claims/policy DB ka read-only MCP server |
| **Day 86** | **Multi-Agent Systems** | • supervisor, handoffs, orchestrator-worker<br>• OpenAI Agents SDK / Claude Agent SDK intro | Supervisor + 2 worker agents | Supervisor + extraction agent + policy-check agent |
| **Day 87** | **Agent Reliability & Safety** | • guardrails, output validation<br>• prompt injection defense, sandboxed code execution<br>• loop/cost limits | Apne agent ko todne ki koshish karo, phir fix karo | Clinical note me injection, PHI leak, infinite loop, cost blowup ko todke fix karna |
| **Day 88** | **Agent Project + Revision** | • tool-using agent via FastAPI + streaming | **Mini project #11:** Working agent API (+ chhota MCP server) | Pre-auth checklist agent API, SSE streaming ke saath, traces visible |

### Order me kya badla (original se)
- Original me Observability (Day 81) Reliability (Day 80) ke baad tha; ab **tracing pehle** (Day 84), taaki MCP, multi-agent aur safety ke kaam me traces dekhke debug kar sako.
- Tool-safety ka primer Day 79 me aaya; deep dive Day 87 (aur Phase 11 me security/compliance).
- Original numbers 73-82 se naye 79-88.

### Dhyan dene wali baat
- Healthcare me agent ka kaam **draft aur checklist** hai, final decision insaan ka. Is rule ko design me hi bandh do (interrupts, approvals).
- Prompt injection healthcare me real risk hai: documents (clinical notes, uploaded PDFs) me instructions chhupi ho sakti hain.

### Phase 10 ka evaluation (Phase 11 shuru karne se pehle)
1. Workflow aur agent me kya farak? Kab agent nahi banana chahiye?
2. ReAct loop ke steps batao. Agent loop ko rokne ke kaunse limits rakhte ho?
3. Tool description kyun matter karti hai? Idempotent aur write tools ko kaise handle karte ho?
4. LangGraph me node, edge, conditional routing aur checkpointing kya hain? Interrupt kab kaam aata hai?
5. MCP kya hai? Tools, resources aur prompts me farak?
6. Prompt injection kya hai? Ek document se hone wala example do aur defense batao.
7. Trace me kya dekhte ho jisse agent ka bug pakda jaata hai? Trajectory eval kya naapta hai?
8. Multi-agent kab zaroori hai aur kab overkill?

---

---

## Phase 11: Production & FDE Skills (Day 89-96)

*FDE = client ke real system me AI ko deploy aur integrate karne wala engineer. 8 din. Phase 7 me Docker, Redis, Auth, webhooks aur OTel basics pehle ho chuke hain, isliye yahan unko **repeat nahi** karte. Yahan focus hai: client-side skills (requirements, scoping, demo, pilot), security/compliance, aur production ka quality gate (CI/CD, dashboards, debugging).*

**Phase ka running project:** **Mini project #12: Mock Client Engagement.** Ek fake client brief (maan lo ek multi-clinic group jiska pre-auth backlog hai) se shuru karke: design doc → integration stub → security checklist → CI/CD → dashboard → demo → postmortem. Ye Phase 12 ke capstone ki dress rehearsal hai. (Project numbering: capstone ab **#13**.)

| Day | Topic | Subtopics | Hands-on | Example hook |
|:---:|---|---|---|---|
| **Day 89** | **FDE Role & Solution Design** | • requirement discovery: sahi sawaal poochna, messy requirements ko problem me badalna<br>• scoping, success metrics, POC → pilot → production<br>• solution design doc, architecture diagram, ADRs (trade-offs likhna) | Fake client brief ka design doc + 2-3 ADRs | Clinic group ka pre-auth backlog: kaun user, kya metric (turnaround time, denial rate), kya scope se bahar |
| **Day 90** | **Client Integrations** | • 3rd-party REST APIs, OAuth with external services<br>• client DB/CRM se connect, ETL<br>• webhooks (Day 59 ka recap)<br>• healthcare data standards ka intro: FHIR, HL7, X12 (concept level)<br>• **DB corner:** (MySQL) client ke legacy MySQL se read-only connect, ETL (MySQL → Postgres), read-only DB user | Webhook receiver + external API sync; public FHIR sandbox se synthetic data padhna | Synthetic FHIR `Patient`/`Claim` resources ko apne Pydantic models me map karna |
| **Day 91** | **LLMOps** | • prompt versioning, semantic caching<br>• cost tracking, latency optimization<br>• model routing, fallbacks | Cache + fallback layer | Chhote model se pehle try, fail ho to bade model par; cost per case track |
| **Day 92** | **Security & Compliance** | • PII/PHI redaction, secrets management<br>• rate limiting, audit logs, data residency<br>• HIPAA (US) aur DPDP (India) ke concepts, BAA kya hota hai<br>• threat model (prompt injection, data leak)<br>• **PII/PHI redaction firewall** (LLM ke input aur output dono par; Presidio jaisi library)<br>• **pre-retrieval ACL filtering** aur region/data residency ka recap<br>• **DB corner:** audit-log table, least-privilege DB role, Postgres row-level security se tenant isolation | Security checklist + threat model apply karo | Audit log me kisne kaunsa record dekha, logs me PHI nahi, tenant isolation test |
| **Day 93** | **CI/CD & Cloud Deploy** | • GitHub Actions: lint → test → **eval gate** → build → deploy<br>• env/secrets per environment<br>• cloud deploy (Cloud Run / ECS / Railway) *(Docker basics Phase 7 me ho chuke)* | RAG/agent app ke liye pipeline jo eval score girne par fail ho | PR me prompt badla to golden-set eval chale aur score gira to merge rok de *(evals thread)* |
| **Day 94** | **Monitoring: OTel Collector & Dashboards** | • structured logs, metrics, alerts<br>• OTel Collector, Grafana/Jaeger dashboards<br>• cost/latency/error metrics, user feedback loop | Dashboard + alerts | Per-clinic request count, p95 latency, token cost, thumbs-up/down feedback *(OTel thread ka aakhri hissa)* |
| **Day 95** | **Demo UIs & Stakeholder Communication** | • Streamlit/Gradio, React se integration<br>• demo script kaise banate hain<br>• non-technical logon ko trade-offs samjhana (accuracy, cost, latency)<br>• "AI galat nikla" wali baat-cheet kaise sambhalte hain<br>• pilot plan, rollout, change management | Client demo UI + 5-minute demo script + pilot plan | Billing staff ko demo: draft checklist, citations, "approve/edit" button |
| **Day 96** | **Production Debugging, Postmortem + Revision** | • hallucination triage, failure analysis<br>• postmortem writing (blameless)<br>• Phase 11 ka revision | Ek failure ka postmortem likho | Trace dekhke wrong policy citation ka root cause (retrieval? chunking? prompt?) |

### Order me kya badla (original se)
- **Cloud Deployment** ab CI/CD ke saath Day 93 me; Docker/compose basics ko repeat nahi kiya (Phase 7 me ho chuke).
- **Monitoring** me OTel Collector + dashboards (Phase 7 ke basics aur Phase 10 ke LLM tracing ke baad ka teesra hissa).
- **Day 93 me eval gate** naya hai, jo evals thread ko CI se jodta hai.
- **Client-side FDE skills** (discovery, scoping, ADRs, stakeholder communication, pilot plan) alag se dikhaye gaye hain, original me sirf Day 83 me thode the.

### Dhyan dene wali baat
- Cloud deploy me real secret ya real data nahi. Free/cheap tier.
- HIPAA/DPDP yahan **concept level** par hai (engineer ke nazariye se); legal advice nahi. Real deployment me compliance team/lawyer ki zaroorat hoti hai.
- Healthcare data standards (FHIR/HL7/X12) ka sirf introduction, gehri detail nahi.

### Phase 11 ka evaluation (Phase 12 shuru karne se pehle)
1. Client ki messy requirement ko kaise problem statement aur success metric me badlate ho? POC se production tak ke stages batao.
2. ADR kya hota hai aur kyun likhte hain?
3. Semantic cache aur model routing kab kaam aate hain aur kab risky?
4. PHI ko logs me aane se kaise rokte ho? Audit log me kya hona chahiye?
5. CI me eval gate kyun lagate hain? Prompt change par regression kaise pakda jaata hai?
6. Dashboard me kaunse 5 metrics rakhoge aur kyun?
7. Client ko bolna hai "AI ne galat jawab diya": kya kahoge, kya fix karoge?
8. Ek hallucination ka postmortem kaise likhte ho (timeline, root cause, fix, prevention)?

---

---

## Phase 12: Capstone Project + Interview & Portfolio Prep (Day 97-109)

*Ye pura roadmap ek jagah jodta hai: Pydantic, FastAPI, RAG, agent, MCP, evals, OTel, Docker, security, FDE skills. 10 din capstone + 3 din interview/portfolio.*

### Capstone: Claims Pre-authorization Assistant (Mini project #13)

Ek pipeline, do modules:

```
Clinical document (PDF)  ->  structured data (Pydantic)  ->  insurance policy RAG  ->  claim checklist agent  ->  pre-auth draft packet  ->  human approval
         [Module B: Clinical Document Intelligence]            [Module C: Policy RAG + Checklist Agent]
```

**Non-negotiable rules**
- **Sirf synthetic ya public data.** Clinical notes aur insurance policies tum khud generate karoge. Tumhari company ka koi code/data nahi, koi real PHI nahi.
- **Diagnosis nahi.** Sirf documentation, extraction, checklist aur draft.
- **Human-in-the-loop.** Final submit insaan approve karega, agent sirf draft deta hai.
- **Har jawab citation ke saath**, policy me na ho to "nahi mila".

**Success metrics (Day 97 me finalize karoge, numbers ke saath)**
Extraction field accuracy, retrieval recall@k, checklist completeness, citation correctness, cost per case, p95 latency.

| Day | Topic | Kya banega | Deliverable |
|:---:|---|---|---|
| **Day 97** | **Requirements** | Problem statement, users (billing/prior-auth coordinator), use-cases, success metrics, scope se bahar kya hai, risk register | Requirements doc |
| **Day 98** | **Architecture & Data Plan** | System design, data flow diagram, tech stack final, **synthetic data plan** (notes aur policies kaise banayenge), DB schema, 3-4 ADRs | Design doc + diagram + ADRs |
| **Day 99** | **Backend Skeleton** | FastAPI project, Postgres + pgvector, API key auth (clinic-wise), Redis queue, Docker compose | Running skeleton |
| **Day 100** | **Module B: Clinical Document Intelligence** | PDF upload → text (scanned ho to OCR) → structured extraction (`PriorAuthCase` Pydantic, validation + retry), PHI redaction, async ingestion job | Document → structured data working |
| **Day 101** | **Module C1: Policy RAG** | Policy ingestion (versioning, dedupe), pre-retrieval ACL filter (clinic-wise), hybrid retrieval, reranking, citations, "I don't know" | Working policy Q&A with citations |
| **Day 102** | **Module C2: Checklist Agent** | LangGraph flow (independent checks parallel branches me): extract → retrieve rule → build checklist → find missing items → draft packet; human approval interrupt; tools | Working agent with approval step |
| **Day 103** | **Integrations & Demo UI** | MCP server (policy/claims lookup), webhook receiver (payer status callback), FHIR-style mapping, Streamlit/React demo UI | End-to-end flow in UI |
| **Day 104** | **Evaluation** | Eval dataset (extraction accuracy, retrieval recall@k, checklist completeness, faithfulness, agent trajectory), run, **fix and re-run** | **Eval report with before/after numbers** |
| **Day 105** | **Observability & Security** | OTel traces + dashboard, audit logs, PII/PHI tests, prompt-injection tests, rate limits, cost guard, threat model, CI eval gate | Hardened app + threat model |
| **Day 106** | **Deploy, README & Demo** | Cloud deploy, README with architecture diagram, 5-minute demo video, limitations section, cost analysis | Live URL + portfolio-ready repo |

**Senior-level artifacts jo repo me hone chahiye** (ye project se zyada impress karte hain)
- Requirements doc, design doc, 3-4 ADRs (kyun ye choose kiya, kyun wo nahi).
- Eval report: numbers (jaise "extraction accuracy X% -> Y%", cost per case).
- Threat model aur security notes.
- Failure postmortem (kahan toota, kaise fix kiya).
- Cost analysis aur runbook (kuch fail ho to kya karna hai).

### Interview & Portfolio Prep (Day 107-109)

| Day | Topic | Kya karna hai |
|:---:|---|---|
| **Day 107** | **GenAI / RAG / Agent Interview Prep** | LLM basics, RAG design, vector search (dot/cosine/L2, ANN), evals, hallucination, cost/latency, agents, prompt injection. "Design a RAG/agent system" jaise sawaal ka framework |
| **Day 108** | **Python & Backend Interview Prep** | Internals (GIL, GC, mutability), async, FastAPI, Pydantic, Redis, Docker. Coding practice (data-structures/problem-solving ke common patterns; zyada weight company ke interview format par) |
| **Day 109** | **Portfolio, Resume & Mock Interviews** | GitHub README polish, resume (10-12 saal ka experience + AI projects ek kahani me), project walkthrough practice (STAR, numbers ke saath), 1-2 mock interviews, FDE scenario sawaal ("client ki messy requirement kaise handle karoge") |

### Order me kya badla (original se)
- Original Phase 12 ke 10 din ko Module B aur Module C me tod diya, aur "Requirements" me success metrics + risk register, "Architecture" me ADRs aur synthetic data plan jode.
- Original Day 100 ("Demo & Interview Prep") ko 3 dedicated interview/portfolio din me badla, kyunki tumhara target (senior AI/FDE role) ke liye ye zyada weight maangta hai.
- Capstone ab **#13** hai (Phase 11 ka Mock Client Engagement #12).

### Dhyan dene wali baat
- **Decision:** capstone ka code **is repository me nahi jaayega.** Is repo me sirf capstone ki *jaankari* (plan, requirements, design notes, lessons) rahegi. Capstone ka asli kaam ek **naye folder me, is repository ke bahar** hoga (folder baad me banega, jab Phase 12 shuru hoga).
- Real hiring ke liye numbers (eval report, cost, latency) sabse zyada kaam aate hain, to unhe repo me clearly dikhana.
- Salary/job guarantee koi nahi deta; ye roadmap tumhe tayyar karta hai, result market aur interview par depend karta hai.

### Phase 12 ka evaluation (Roadmap complete hone par)
1. Capstone ka 2-minute pitch do: problem, solution, numbers, trade-offs.
2. Ek failure batao jo tumhe eval ya trace me mila aur tumne fix kiya.
3. Isse production me kaise le jaoge? Kya risk hai? Kya scope se bahar rakha aur kyun?
4. Agar client bole "ye galat jawab de raha hai", to tum kya karoge?
5. Is project me prompt injection aur PHI leak se kaise bachaya?

---

## Roadmap summary

| Item | Value |
|---|---|
| Total din | **109** (Day 1-109) |
| Phases | 0-12 (+ 2B) |
| Mini projects | 13 (capstone #13) |
| Evals thread | Day 70 (basics), Day 77 (RAG evals), Day 84 (trajectory), Day 93 (CI eval gate), Day 104 (capstone eval) |
| OTel thread | Day 54 (basics), Day 84 (LLM tracing), Day 94 (Collector + dashboards), Day 105 (capstone) |
| DB thread | Day 16 (SQLite), Day 47 (Postgres + MySQL), Day 58 (MongoDB) + 19 DB corners |
| Interview prep | Har phase ke evaluation sawal + Day 107-109 |

*Note:* pehle ~113 din ka andaaza tha. Final 109 (106 + 3 DB din) isliye hai kyunki mini projects aur evals ke din phases ke andar fold ho gaye.

---

## Appendix (roadmap ke andar nahi, baad me ya reading ke liye)

### A. Concept-level topics (poora din nahi; samajhne ke liye reading ya chhota demo)
| Topic | Kya hai | Kahan jodoge |
|---|---|---|
| **Zanzibar-style permission graph (ReBAC)** | Google ka relationship-based access control; tools: OpenFGA, SpiceDB. Pre-retrieval ACL filtering ka advanced roop | Capstone ke baad ya system design roadmap me |
| **Event-driven change data capture (CDC)** | Source DB badle to vector index sync rakhna (Debezium, Kafka); halka version: outbox pattern, Postgres `LISTEN/NOTIFY` | Day 73 (ingestion) / Day 90 (integrations) ke baad reading; system design roadmap me |

### B. Alag track (is roadmap ke scope se bahar)
Edge AI / on-device inference, edge vision AI, pixel-level forensics. Ye ML/computer-vision/embedded specialization hai. Applied AI/FDE target ke liye zaroori nahi.

---

*Roadmap v2 ke saare phases (0-12) likh diye gaye hain. Ab evaluation: tum poori file padho aur batao kya badalna hai.*
