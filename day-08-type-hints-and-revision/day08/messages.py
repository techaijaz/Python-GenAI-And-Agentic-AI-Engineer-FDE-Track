# Day 8 ka naya hissa: chat Message (TypedDict + Literal) aur tool signatures (Callable)
from collections.abc import Callable
from typing import Any, Literal, NotRequired, TypedDict


class Message(TypedDict):
    role: Literal["user", "assistant", "system"]
    content: str
    name: NotRequired[str]  # optional key


type ToolFn = Callable[[dict[str, Any]], str]


def lookup_patient(args: dict[str, Any]) -> str:
    return f"synthetic patient #{args['id']}"


TOOLS: dict[str, ToolFn] = {"lookup_patient": lookup_patient}


def run_tool(name: str, args: dict[str, Any]) -> str | None:
    tool = TOOLS.get(name)  # ToolFn | None
    if tool is None:
        return None
    return tool(args)


def last_user_message(history: list[Message]) -> Message | None:
    for msg in reversed(history):
        if msg["role"] == "user":
            return msg
    return None


def first[T](items: list[T]) -> T | None:
    return items[0] if items else None


if __name__ == "__main__":
    history: list[Message] = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Find patient 7"},
    ]
    print(last_user_message(history))
    print(run_tool("lookup_patient", {"id": 7}), run_tool("nope", {}))
    print(first([3, 4]), first(["a"]), first([]))
