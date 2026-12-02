# Python → GenAI & Agentic AI Engineer (FDE Track)
### 100 Din ka Roadmap — Scratch se Production tak

> **Goal:** Python ko andar se samajhna (internals), phir uske upar **Generative AI, Agentic AI aur Forward Deployed Engineering (FDE)** ki skills banana.
> **Kya NAHI padhna:** Pura Data Science, Deep Learning se model training, Computer Vision, Django/Flask, TensorFlow. Sirf utna hi lenge jitna GenAI/Agentic kaam me lagta hai.
> **Daily time:** 1.5–2 ghante (concept 45 min + hands-on 60 min + revision 15 min)
> **Total:** ~100 din (≈ 14–15 hafte). Roz 3–4 ghante do to ~8 hafte.

---

## Teaching Format (har lesson aise chalega)

Jab tum bologe **"Day X start karo"**, main us din ka lesson is format me padhaunga:

1. **Concept**: Hinglish me, simple bhasha me
2. **JS/PHP se comparison**: tum jo pehle se jaante ho usse jodkar
3. **Code example**: chhota, chalne wala code
4. **Andar kya ho raha hai**: internals ki taraf se (jahan bhi relevant ho)
5. **Hands-on task**: tumhe khud karna hai
6. **Interview question**: 1–2 sawaal
7. **Mini quiz**: 3–5 sawaal, agla din shuru hone se pehle

**Rules:**
- Har din ka code GitHub repo `python-ai-journey/dayXX/` me commit karna hai
- Har phase ke end me ek **Revision Day** hota hai, use skip nahi karna
- Kuch samajh na aaye to wahi ruk jao, aage mat bhago

---

## Phases Overview

| Phase | Topic | Days | Kyun zaroori hai |
|---|---|---|---|
| 0 | Setup & Modern Tooling | 1–2 | `uv`, ruff, pytest: modern Python workflow |
| 1 | Core Python (Fast Track) | 3–7 | Syntax jaldi, JS se compare karke |
| 2 | **Python Internals** | 8–20 | Memory, GC, bytecode, GIL: asli samajh |
| 3 | OOP Deep Dive | 21–28 | Descriptors, MRO, metaclass: Pydantic/LangChain ki neev |
| 4 | Pythonic Code + Standard Library | 29–35 | Decorators, collections, itertools, logging, testing |
| 5 | Concurrency & Async | 36–40 | Parallel LLM calls, streaming |
| 6 | Data Essentials for AI | 41–46 | NumPy (embeddings ka math), Pandas, document parsing, chunking |
| P | *(Optional)* Predictive AI Basics | +5 din | scikit-learn: classification/regression ka intro |
| 7 | Backend with FastAPI | 47–56 | AI ko API banakar serve karna |
| 8 | GenAI Foundations | 57–64 | LLM APIs, prompting, structured output, tool calling, embeddings |
| 9 | RAG | 65–72 | Apne data par AI |
| 10 | **Agentic AI** | 73–82 | Agents, LangGraph, MCP, multi-agent |
| 11 | Production & FDE Skills | 83–90 | Deploy, integrate, monitor, secure |
| 12 | Capstone Project | 91–100 | Portfolio-ready project |

> **Udemy course (Hitesh & Piyush, *Full Stack Generative and Agentic AI with Python*):** ise **Phase 8–10** ke saath companion ki tarah use karo. Pehle 7 phase iski neev majboot karenge.

---

## Phase 0: Setup & Modern Tooling (Day 1–2)

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 1** | **Python Setup & uv** | • Python 3.12/3.13 install<br>• `uv` install karna<br>• `uv init`, `uv add`, `uv run`<br>• virtual environment ka concept (Node ke `node_modules` se compare)<br>• `pyproject.toml` (= `package.json`)<br>• `python -m`<br>• REPL | Project `python-ai-journey` banao, `uv add requests`, ek script chalao jo GitHub API se tumhara profile laaye |
| **Day 2** | **Dev Tooling (ruff, mypy, pytest)** | • `ruff` (linting + formatting)<br>• `mypy` basics<br>• `pytest`: pehla test<br>• Jupyter / VS Code notebooks (`uv add --dev ipykernel`)<br>• `.gitignore` for Python | Ek function likho, uska test likho, ruff aur mypy dono pass karao |

---

## Phase 1: Core Python Fast Track (Day 3–7)
*JS developer ke liye: sirf farak aur Python-specific cheezein.*

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 3** | **Data Types & Strings** | • Dynamic + strong typing (`"1" + 1` error deta hai, JS jaisa nahi)<br>• `int` (arbitrary precision), `float`, `bool`, `None`<br>• truthiness<br>• strings: slicing, methods, f-strings, multiline<br>• `input/print` | String utilities: slugify, word count, palindrome |
| **Day 4** | **Collections & Comprehensions** | • `list`, `tuple`, `dict`, `set`: operations, slicing, unpacking (`a, *b = ...`)<br>• comprehensions (list/dict/set)<br>• `enumerate`, `zip`, `sorted(key=...)`, `any/all` | Ek paragraph se word frequency counter + top 10 words |
| **Day 5** | **Control Flow & Functions** | • `if/elif`, `match` (pattern matching)<br>• loops, `for...else`, walrus `:=`<br>• functions: default args (mutable default trap), `*args/kwargs`, keyword-only, positional-only<br>• lambda<br>• functions as first-class objects | Calculator jo `match` use kare + ek bug dikhao mutable default ka |
| **Day 6** | **Modules, Exceptions & File I/O** | • Modules & packages<br>• `__name__ == "__main__"`<br>• absolute/relative imports, `__init__.py`<br>• exceptions: `try/except/else/finally`, `raise`, custom exceptions, exception chaining<br>• file I/O with `with` | CLI jo text file padhe, errors handle kare, stats print kare |
| **Day 7** | **Type Hints + Revision** | • Type hints deep: `list[int]`, `dict[str, Any]`, `X \| None`, `Literal`, `TypedDict`, `Callable`, generics basics<br>• *kyun:* Pydantic, FastAPI, LLM structured output sab inhi par chalte hain | Pichle saare code ko type-annotate karo, `mypy --strict` pass karao |

---

## Phase 2: Python Internals (Day 8–20) ⭐
*Yahi tumhe "Python user" se "Python engineer" banayega.*

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 8** | **CPython Architecture** | • CPython vs PyPy vs Jython<br>• compile pipeline: source → tokens → AST → bytecode → PVM<br>• `ast` module, `compile()`<br>• `.pyc` & `__pycache__` | `ast.dump()` se ek function ka tree print karo, samjho |
| **Day 9** | **Bytecode & dis** | • Bytecode & `dis`<br>• stack-based VM<br>• common opcodes (`LOAD_FAST`, `LOAD_GLOBAL`, `BINARY_OP`, `CALL`)<br>• local variable global se fast kyun hai | Do loop versions ka `dis` + `timeit` se compare |
| **Day 10** | **Everything is an Object** | • `PyObject` structure (refcount, type, value)<br>• `id()`, `type()`<br>• `is` vs `==`<br>• type objects, `type(type)` | Experiments: functions, classes, modules sab objects hain, prove karo |
| **Day 11** | **Names vs Objects** | • assignment = binding, copy nahi<br>• aliasing<br>• mutable vs immutable andar se<br>• shallow vs deep copy (`copy` module)<br>• argument passing ("pass by object reference") | "Bug dhundho" exercises: aliasing aur mutation wale 5 puzzles |
| **Day 12** | **Memory Allocation** | • Python ka private heap<br>• `pymalloc`: arenas → pools → blocks<br>• small (≤512 bytes) vs large objects<br>• object overhead<br>• `sys.getsizeof`<br>• `tracemalloc` intro | Alag-alag objects ka size napo; `tracemalloc` se ek script ki memory track karo |
| **Day 13** | **Interning & Caching** | • small int cache (-5 se 256)<br>• string interning, `sys.intern`<br>• constant folding<br>• `a is b` kabhi True kabhi False kyun | `is` experiments + explain karo har result |
| **Day 14** | **Reference Counting** | • incref/decref<br>• `sys.getrefcount`<br>• `del` ka asli matlab<br>• object kab marta hai<br>• `__del__`<br>• `weakref` | Refcount track karo alag-alag situations me; weakref cache banao |
| **Day 15** | **Garbage Collector** | • circular references ki problem<br>• generational GC, thresholds (`gc.get_threshold`)<br>• `gc.collect`, `gc.get_objects`<br>• memory leak debugging<br>• (naye versions me GC design badal raha hai, apne version ke docs dekho) | Cycle banao, GC disable/enable karke dekho, `tracemalloc` se leak pakdo |
| **Day 16** | **List Internals** | • dynamic array<br>• over-allocation, amortized O(1) append<br>• list vs tuple memory<br>• time complexity table (list ops) | `getsizeof` se list growth pattern dekho aur plot karo |
| **Day 17** | **Dict & Set Internals** | • hash table<br>• `hash()`, `__hash__`/`__eq__`<br>• collisions, open addressing<br>• compact dict (insertion order kyun maintain hota hai)<br>• keys hashable kyun honi chahiye | Custom class ko dict key banao, hash todo, behaviour dekho |
| **Day 18** | **Scope & Namespaces** | • LEGB rule<br>• `global`/`nonlocal`<br>• closures, `__closure__`, cell objects<br>• `locals()`/`globals()`<br>• loop me late-binding gotcha | Counter closure + late-binding bug fix |
| **Day 19** | **Frames, Iterators & Generators** | • Frames, iterators, generators<br>• frame objects, call stack, recursion limit<br>• `inspect`<br>• iterator protocol (`__iter__`, `__next__`)<br>• generators: frame suspend kaise hota hai, `yield`, `send`, `yield from` | 1GB file ko generator pipeline se line-by-line process karo (*LLM token streaming ka base*) |
| **Day 20** | **GIL & Profiling + Revision** | • GIL<br>• kya hai, kyun hai<br>• CPU-bound vs IO-bound par asar<br>• free-threaded build (3.13+)<br>• profiling: `cProfile`, `timeit` | Same task: threads vs processes benchmark |

---

## Phase 3: OOP Deep Dive (Day 21–28)

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 21** | **Classes & Objects** | • class/object<br>• `__new__` vs `__init__`<br>• `self`<br>• instance vs class attributes<br>• `__dict__`<br>• attribute lookup order | `Message` class (role, content) banao |
| **Day 22** | **Methods & Encapsulation** | • instance / class / static methods<br>• alternative constructors (`from_dict`)<br>• encapsulation: `_` aur `__` (name mangling) | `Message.from_dict()`, `to_dict()` |
| **Day 23** | **Inheritance & MRO** | • Inheritance<br>• `super()`<br>• MRO & C3 linearization<br>• multiple inheritance<br>• mixins | `LoggingMixin`, `RetryMixin` banao |
| **Day 24** | **Dunder (Magic) Methods** | • Dunder methods<br>• `__repr__`/`__str__`<br>• comparison<br>• `__len__`, `__getitem__`, `__iter__`, `__contains__`<br>• `__call__`<br>• `__enter__`/`__exit__`<br>• operator overloading | `Conversation` class jo list ki tarah behave kare (messages store kare) |
| **Day 25** | **Abstraction & Protocols** | • Abstraction<br>• `ABC`, `@abstractmethod`<br>• duck typing<br>• `typing.Protocol`<br>• Strategy pattern | `LLMProvider` ABC + `FakeOpenAI`, `FakeClaude` implementations (*real AI apps me yahi pattern hai*) |
| **Day 26** | **Descriptors & __slots__** | • Descriptors<br>• `__get__`/`__set__`<br>• `@property` andar se kaise kaam karta hai<br>• `__slots__` (memory bachana, internals link) | Validated field descriptor = mini Pydantic |
| **Day 27** | **Dataclasses, Enum & Metaclasses** | • `dataclasses` (`field`, `frozen`, `slots=True`)<br>• `enum`<br>• `NamedTuple`<br>• Metaclasses basics<br>• `type()` se dynamic class<br>• `__init_subclass__`<br>• class decorators | Plugin registry with `__init_subclass__` |
| **Day 28** | **Design Patterns + Revision** | • Design patterns for AI apps: factory, strategy, registry, dependency injection, composition > inheritance | **Mini project:** `@tool` decorator jo function ko register kare aur type hints se JSON schema banaye (*Phase 10 me agents isi par chalenge*) |

---

## Phase 4: Pythonic Code + Standard Library (Day 29–35)

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 29** | **Decorators & Context Managers** | • Decorators deep (arguments wale, `functools.wraps`, stacking)<br>• context managers (`contextlib.contextmanager`) | `@retry(times=3)`, `@timer` decorators (*LLM API retry ke liye*) |
| **Day 30** | **collections, itertools, functools** | • `collections`: Counter, defaultdict, deque, ChainMap<br>• `itertools`: chain, islice, groupby, `batched`<br>• `functools`: `lru_cache`, `cache`, `partial`, `reduce` | 1000 texts ko 100-100 ke batches me todo (*embedding API batching*) |
| **Day 31** | **Files & Data Formats** | • `pathlib`, `os`, `shutil`, `glob`, `tempfile`<br>• `json`, `csv`<br>• JSONL format (AI datasets me common) | Folder ke saare `.txt` files → ek JSONL dataset |
| **Day 32** | **Regex, Datetime & Hashing** | • `re` (regex)<br>• `datetime`, `zoneinfo`<br>• `uuid`<br>• `hashlib` (content hash se embedding cache)<br>• `base64` (images LLM ko bhejna) | Text cleaner: emails/phones mask karo (PII redaction) |
| **Day 33** | **Logging, CLI & Config** | • `logging` properly (levels, handlers, formatters)<br>• `argparse` / `typer` CLI<br>• `subprocess`<br>• `os.environ` + `python-dotenv` (API keys) | CLI tool with logging + `.env` config |
| **Day 34** | **Testing with pytest** | • Testing: pytest fixtures, `parametrize`, `unittest.mock` (LLM calls ko mock karna), coverage | Phase 3 ke code ke tests, fake LLM ke saath |
| **Day 35** | **HTTP Clients + Revision** | • HTTP: `requests` vs `httpx`<br>• timeouts, retries (`tenacity`), status handling, rate limits | Public API ko retry + timeout ke saath call karo |

---

## Phase 5: Concurrency & Async (Day 36–40)
*LLM apps 90% IO-bound hote hain, isliye async sabse zaroori skill hai.*

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 36** | **Threading** | • IO-bound vs CPU-bound<br>• `threading`, `ThreadPoolExecutor`<br>• race condition, `Lock` | 20 URLs parallel fetch |
| **Day 37** | **Multiprocessing** | • `multiprocessing`, `ProcessPoolExecutor`<br>• kab kya use karein<br>• GIL revisit | CPU-heavy task processes se fast karo |
| **Day 38** | **asyncio Basics** | • event loop (Node.js event loop se compare!)<br>• coroutines, `async/await`<br>• tasks, `gather`, `asyncio.run` | Async version of Day 36 |
| **Day 39** | **asyncio Advanced** | • `Semaphore` (LLM rate limiting)<br>• timeouts, `TaskGroup`, cancellation<br>• async generators & `async for` (token streaming)<br>• async context managers | 50 prompts concurrently, max 5 ek saath (fake LLM) |
| **Day 40** | **Async I/O Patterns + Revision** | • `httpx.AsyncClient`, `aiofiles`<br>• async ke pitfalls (async me blocking call)<br>• `asyncio.Queue` producer-consumer | Async pipeline: fetch → clean → "summarize" (stub) |

---

## Phase 6: Data Essentials for AI (Day 41–46)
*Sirf utna jitna GenAI me lagta hai, pura data science nahi.*

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 41** | **NumPy Basics** | • NumPy<br>• ndarray vs list (contiguous memory, internals link)<br>• dtype, shape, reshape<br>• broadcasting<br>• vectorization | Loop vs NumPy speed comparison |
| **Day 42** | **NumPy for AI (Vectors)** | • NumPy for AI: vectors, dot product, norm, cosine similarity, matrix multiplication (*embeddings ka poora math yahi hai*) | Cosine similarity search from scratch |
| **Day 43** | **Pandas Basics** | • Pandas: Series, DataFrame<br>• `read_csv/excel/json`<br>• filter, select, `groupby`, `merge`, `apply` | Messy CSV clean karo |
| **Day 44** | **Pandas for AI + Matplotlib** | • Pandas for AI workflows (text cleaning, dedupe, JSONL export, eval results analysis)<br>• Matplotlib basics (line, bar, hist) | LLM eval results ka chart |
| **Day 45** | **Document Parsing & Scraping** | • Document parsing: PDF (`pymupdf`), DOCX (`python-docx`), HTML (`BeautifulSoup`)<br>• scraping (`httpx` + bs4), `playwright` intro | URL / PDF → clean text extractor |
| **Day 46** | **Tokens & Chunking** | • Tokens ka concept (`tiktoken`)<br>• chunking strategies: fixed, recursive, heading-based, overlap | Chunker function + tests (*RAG ki pehli eent*) |

### Optional Module P: Predictive AI Basics (+5 din, Phase 6 ke baad)
| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **P1** | **ML Fundamentals** | • ML kya hai<br>• supervised vs unsupervised<br>• train/test split<br>• overfitting | Ek dataset ko train/test me todo |
| **P2** | **Regression Models** | • scikit-learn basics<br>• Linear Regression<br>• Logistic Regression | House price predictor |
| **P3** | **Trees & Metrics** | • Decision Tree, Random Forest<br>• accuracy, precision, recall, F1 | Models compare karo metrics se |
| **P4** | **Text Classification** | • TF-IDF vs embeddings<br>• embeddings + classifier | Spam/ham classifier |
| **P5** | **Serving ML Models** | • model save/load (joblib)<br>• FastAPI se serve karna (Phase 7 ke baad) | Prediction API |

> Is module ko chhod bhi sakte ho. GenAI/Agentic ke liye ye must nahi hai, par "predictive vs generative" ka farak interviews me poocha jaata hai.

---

## Phase 7: Backend with FastAPI (Day 47–56)

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 47** | **Pydantic v2** | • Pydantic v2 deep: `BaseModel`, `Field`, `field_validator`, `model_validator`, serialization, `model_json_schema()` (*LLM tools isi se bante hain*), `pydantic-settings` | Day 28 ka `@tool` Pydantic se rewrite karo |
| **Day 48** | **FastAPI Basics** | • ASGI vs WSGI<br>• `uvicorn`<br>• routing, path/query params, request body, `response_model`, status codes, `/docs` | Notes CRUD (in-memory) |
| **Day 49** | **Dependency Injection & Structure** | • `Depends` (dependency injection)<br>• `APIRouter`<br>• project structure<br>• settings<br>• lifespan events | Notes app ko proper structure me todo |
| **Day 50** | **Database (SQLAlchemy + Alembic)** | • SQLAlchemy 2.0 (async)<br>• models, sessions, relationships<br>• Alembic migrations<br>• Postgres (Docker) | Notes app + Postgres |
| **Day 51** | **Authentication** | • Auth: OAuth2 password flow, JWT, password hashing<br>• API key auth (B2B/FDE me common)<br>• CORS | Login + protected routes |
| **Day 52** | **Middleware, Errors & Uploads** | • Error handlers, middleware, request IDs, logging<br>• `BackgroundTasks`<br>• file upload (*RAG ke liye document upload*) | PDF upload endpoint |
| **Day 53** | **Streaming (SSE, WebSockets)** | • Streaming: `StreamingResponse`, Server-Sent Events, WebSockets (*chat UI ke liye*) | Fake token-streaming endpoint + simple HTML client |
| **Day 54** | **Testing FastAPI** | • Testing: `TestClient`, async tests, dependency overrides, DB fixtures | Pure app ke tests |
| **Day 55** | **Redis & Background Jobs** | • Redis basics, caching<br>• task queues (Celery / ARQ) | Async document ingestion job |
| **Day 56** | **Docker + Revision** | • Docker: Dockerfile (uv ke saath), docker-compose (app + postgres + redis) | Ek command se poora stack up |

---

## Phase 8: GenAI Foundations (Day 57–64)
*Udemy course ka GenAI part yahan se saath chalao.*

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 57** | **How LLMs Work** | • LLM kaise kaam karta hai: tokens, context window, next-token prediction, transformer/attention (intuition level)<br>• temperature, top_p<br>• open vs closed models<br>• pricing | Token counter + cost calculator |
| **Day 58** | **LLM APIs** | • LLM APIs: OpenAI SDK + Anthropic SDK<br>• messages format (system/user/assistant)<br>• errors, retries, async client | Day 25 ka `LLMProvider` ab real APIs ke saath |
| **Day 59** | **Prompt Engineering** | • Prompt engineering: zero/few-shot, roles, delimiters, chain-of-thought<br>• prompt templates (Jinja2)<br>• prompt versioning | Apni prompt library banao |
| **Day 60** | **Structured Output** | • Structured output: JSON mode, Pydantic schemas, `instructor` library, validation + retry | Unstructured invoice text → Pydantic object |
| **Day 61** | **Streaming Chat & Memory** | • Streaming chat<br>• conversation memory (window, summary)<br>• context management | FastAPI SSE chat endpoint with real LLM |
| **Day 62** | **Tool / Function Calling** | • Tool / function calling: JSON schema, tool call loop, parallel tool calls | Day 28 ke `@tool` registry ko LLM se jodo |
| **Day 63** | **Embeddings** | • Embeddings: kya hain, models, similarity, use cases (search, clustering, classification) | 100 FAQs par semantic search (NumPy) |
| **Day 64** | **Local & Open Models + Revision** | • Local/open models: Ollama, Hugging Face `transformers` intro<br>• multimodal (image input) | Same app local model ke saath chalao |

---

## Phase 9: RAG (Day 65–72)

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 65** | **RAG Architecture** | • RAG architecture: ingest → chunk → embed → store → retrieve → generate<br>• RAG vs fine-tuning | **Naive RAG in pure Python** (koi framework nahi) |
| **Day 66** | **Vector Databases** | • Vector DBs: Chroma (local), pgvector, Qdrant<br>• HNSW concept<br>• metadata filtering | Day 65 ko pgvector par shift karo |
| **Day 67** | **Ingestion Pipeline** | • Ingestion pipeline: loaders, cleaning, chunking, metadata, hash se dedupe, incremental updates | Folder watcher → auto-ingest |
| **Day 68** | **Retrieval Quality** | • Retrieval quality: hybrid search (BM25 + vector), reranking, query rewriting, multi-query, HyDE | Before/after quality compare |
| **Day 69** | **Grounded Generation** | • Generation: citations, grounding prompts, "I don't know" handling, context compression | Citations wale answers |
| **Day 70** | **LangChain / LlamaIndex** | • LangChain / LlamaIndex intro: kya dete hain, kab use karein, kab nahi | Same RAG LangChain me, compare karo |
| **Day 71** | **RAG Evaluation** | • RAG evaluation: recall@k, MRR, faithfulness, LLM-as-judge, RAGAS, golden dataset | 30 questions ka eval set + score |
| **Day 72** | **RAG Project + Revision** | • RAG Project: FastAPI + pgvector + upload + chat with citations | Deploy-ready RAG app |

---

## Phase 10: Agentic AI (Day 73–82) ⭐

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 73** | **Agent Fundamentals** | • Agent kya hai: workflow vs agent, ReAct loop, planning<br>• agent kab NAHI banana | **Agent loop from scratch** (while loop + tools) |
| **Day 74** | **Tool Design** | • Tool design: achhe descriptions, tool errors, idempotency, human-in-the-loop confirmation | File/DB tools with confirmation |
| **Day 75** | **Agent Memory** | • Memory: short-term (messages), long-term (vector/DB), state management | Agent jo pichli baatein yaad rakhe |
| **Day 76** | **LangGraph Basics** | • LangGraph: state graph, nodes, edges, conditional routing, checkpointing | Research agent |
| **Day 77** | **LangGraph Advanced** | • LangGraph advanced: interrupts (human approval), persistence, event streaming | Approval wala workflow |
| **Day 78** | **MCP (Model Context Protocol)** | • MCP (Model Context Protocol): server/client, tools/resources/prompts<br>• Python me MCP server banana | Apne Postgres DB ka MCP server |
| **Day 79** | **Multi-Agent Systems** | • Multi-agent patterns: supervisor, handoffs, orchestrator-worker<br>• OpenAI Agents SDK / Claude Agent SDK intro | Supervisor + 2 worker agents |
| **Day 80** | **Agent Reliability & Safety** | • Agent reliability: guardrails, output validation, prompt injection defense, sandboxed code execution, loop/cost limits | Apne agent ko todne ki koshish karo, phir fix karo |
| **Day 81** | **Observability & Evals** | • Observability & evals: tracing (Langfuse / LangSmith), trajectory evaluation, eval datasets | Agent traces dekho aur debug karo |
| **Day 82** | **Agent Project + Revision** | • Agent Project: tool-using agent via FastAPI + streaming | Working agent API |

---

## Phase 11: Production & FDE Skills (Day 83–90)
*FDE = client ke real system me AI ko deploy aur integrate karne wala engineer.*

| Day | Topic | Subtopics | Hands-on |
|:---:|---|---|---|
| **Day 83** | **FDE Role & Solution Design** | • FDE role: requirement discovery, scoping, POC → production<br>• solution design doc, architecture diagrams | Ek fake client brief ka design doc likho |
| **Day 84** | **Client Integrations** | • Integrations: webhooks, 3rd-party REST APIs (e.g., Shopify), OAuth with external services, client DB/CRM se connect, ETL | Webhook receiver + external API sync |
| **Day 85** | **LLMOps** | • LLMOps: prompt versioning, semantic caching, cost tracking, latency optimization, model routing, fallbacks | Cache + fallback layer |
| **Day 86** | **Security & Compliance** | • Security & compliance: PII redaction, secrets management, rate limiting, audit logs, data residency | Security checklist apply karo |
| **Day 87** | **Cloud Deployment & CI/CD** | • Deployment: Docker → cloud (AWS ECS / GCP Cloud Run / Railway)<br>• CI/CD with GitHub Actions | RAG app deploy karo |
| **Day 88** | **Monitoring** | • Monitoring: structured logs, metrics, OpenTelemetry basics, alerts, user feedback loop | Dashboard + alerts |
| **Day 89** | **Demo UIs** | • Fast demo UIs: Streamlit / Gradio<br>• React frontend se integration | Client demo UI |
| **Day 90** | **Production Debugging + Revision** | • Production AI debugging: hallucination triage, failure analysis, postmortem writing | Ek failure ka postmortem |

---

## Phase 12: Capstone Project (Day 91–100)

| Day | Topic | Subtopics | Deliverable |
|:---:|---|---|---|
| **Day 91** | **Requirements** | • problem statement<br>• users & use-cases<br>• success metrics | Requirements doc |
| **Day 92** | **Architecture** | • system design<br>• tech stack final<br>• data flow diagram | Design doc + diagram |
| **Day 93** | **Backend Setup** | • FastAPI project<br>• DB schema, auth<br>• Docker compose | Running skeleton |
| **Day 94** | **RAG Layer** | • ingestion pipeline<br>• vector store<br>• retrieval + citations | Working Q&A |
| **Day 95** | **Agent Layer** | • tools, LangGraph flow<br>• memory | Working agent |
| **Day 96** | **Integrations** | • MCP server<br>• external APIs / webhooks<br>• demo UI | End-to-end flow |
| **Day 97** | **Evaluation** | • eval dataset<br>• RAG + agent evals<br>• fixes | Eval report |
| **Day 98** | **Observability & Security** | • tracing, logs<br>• guardrails, PII, rate limits | Hardened app |
| **Day 99** | **Deployment** | • cloud deploy<br>• CI/CD pipeline | Live URL |
| **Day 100** | **Demo & Interview Prep** | • demo video<br>• README + architecture<br>• project walkthrough practice | Portfolio-ready project |

**Capstone ideas (ek chuno):**
1. **E-commerce Support Agent**: store policies par RAG + order lookup tool (MCP) + human handoff
2. **Document Intelligence API**: PDF upload → structured extraction → Q&A with citations
3. **AI Ops Assistant**: multi-agent system jo company ke internal tools (Sheets, DB, APIs) par kaam kare

---

## Master Ecosystem List (pure course me kya-kya aayega)

| Category | Modules / Libraries |
|---|---|
| **Tooling** | `uv`, `pyproject.toml`, `ruff`, `mypy`, `pytest`, Jupyter, Docker, GitHub Actions |
| **Internals** | `dis`, `ast`, `sys`, `gc`, `tracemalloc`, `inspect`, `weakref`, `timeit`, `cProfile` |
| **Standard Library** | `os`, `pathlib`, `json`, `csv`, `re`, `datetime`, `zoneinfo`, `uuid`, `hashlib`, `base64`, `logging`, `argparse`, `subprocess`, `collections`, `itertools`, `functools`, `typing`, `dataclasses`, `enum`, `contextlib`, `copy`, `abc` |
| **Concurrency** | `threading`, `multiprocessing`, `concurrent.futures`, `asyncio` |
| **HTTP & Utils** | `httpx`, `requests`, `tenacity`, `python-dotenv`, `typer`, `aiofiles` |
| **Data** | `numpy`, `pandas`, `matplotlib`, `pymupdf`, `python-docx`, `beautifulsoup4`, `playwright`, `tiktoken` |
| **Backend** | `pydantic`, `pydantic-settings`, `fastapi`, `uvicorn`, `sqlalchemy`, `alembic`, `redis`, `celery`/`arq` |
| **GenAI** | `openai`, `anthropic`, `instructor`, `jinja2`, `ollama`, `transformers` (intro) |
| **RAG** | `chromadb`, `pgvector`, `qdrant-client`, `rank-bm25`, `langchain`, `llama-index`, `ragas` |
| **Agentic** | `langgraph`, `mcp` (FastMCP), OpenAI Agents SDK, Claude Agent SDK |
| **Prod/Obs** | `langfuse`, `opentelemetry`, `streamlit`, `gradio` |
| *(Optional)* | `scikit-learn` |

---

## Progress Tracker

```
Phase 0  [ ] [ ]
Phase 1  [ ] [ ] [ ] [ ] [ ]
Phase 2  [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Phase 3  [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Phase 4  [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Phase 5  [ ] [ ] [ ] [ ] [ ]
Phase 6  [ ] [ ] [ ] [ ] [ ] [ ]
Phase 7  [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Phase 8  [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Phase 9  [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Phase 10 [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Phase 11 [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Phase 12 [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
```

---

## Recommended Resources
- **Book:** *CPython Internals*, Anthony Shaw (Phase 2)
- **Book:** *Fluent Python* (2nd ed.), Luciano Ramalho (Phase 3–4)
- **Docs:** docs.python.org, FastAPI docs, Pydantic docs, LangGraph docs, MCP docs
- **Course:** Udemy, *Full Stack Generative and Agentic AI with Python* (Phase 8–10 companion)

> **Shuru karne ke liye bas bolo: "Day 1 start karo"** 🚀
