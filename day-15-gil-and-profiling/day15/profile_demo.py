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
