from __future__ import annotations

import asyncio
import json
from typing import Any

import ollama

from app.config import settings
from app.mcp_client import KubernetesMCPClient
from app.rag import RunbookStore

SYSTEM_PROMPT = """
You are a read-only Kubernetes troubleshooting assistant.

Available capabilities:
1. search_runbooks: approved local troubleshooting guidance from RAG.
2. MCP Kubernetes tools: live or mock pod status, description, events, and logs.

Rules:
- Use search_runbooks for troubleshooting guidance.
- Use Kubernetes tools when a question needs cluster evidence.
- Never claim an action was performed unless a tool result proves it.
- Never delete, restart, scale, patch, apply, or modify a resource.
- Distinguish observed evidence, likely cause, and recommended commands.
- Do not claim a root cause unless status/log evidence supports it.
- Keep the final answer practical and concise.
""".strip()

RAG_TOOL = {
    "type": "function",
    "function": {
        "name": "search_runbooks",
        "description": "Search approved local Kubernetes troubleshooting runbooks.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Troubleshooting topic or error"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 5, "default": 3},
            },
            "required": ["query"],
        },
    },
}


def _get(value: Any, name: str, default: Any = None) -> Any:
    if isinstance(value, dict):
        return value.get(name, default)
    return getattr(value, name, default)


def _assistant_message(response: Any) -> Any:
    return _get(response, "message")


def _serializable_message(message: Any) -> dict[str, Any]:
    if isinstance(message, dict):
        return message
    dump = getattr(message, "model_dump", None)
    if dump:
        return dump(exclude_none=True)
    return {"role": "assistant", "content": _get(message, "content", "")}


async def answer(question: str) -> str:
    rag = RunbookStore()
    llm = ollama.AsyncClient(host=settings.ollama_host)
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    async with KubernetesMCPClient() as mcp:
        tools = [RAG_TOOL, *(await mcp.ollama_tools())]

        for _ in range(settings.max_agent_steps):
            response = await llm.chat(model=settings.chat_model, messages=messages, tools=tools)
            message = _assistant_message(response)
            messages.append(_serializable_message(message))
            tool_calls = _get(message, "tool_calls", []) or []
            if not tool_calls:
                return str(_get(message, "content", "No response generated."))

            for call in tool_calls:
                function = _get(call, "function", {})
                name = _get(function, "name", "")
                arguments = _get(function, "arguments", {}) or {}
                if isinstance(arguments, str):
                    try:
                        arguments = json.loads(arguments)
                    except json.JSONDecodeError:
                        arguments = {}

                if name == "search_runbooks":
                    result = rag.search_as_text(
                        str(arguments.get("query", question)),
                        int(arguments.get("limit", 3)),
                    )
                else:
                    result = await mcp.call(name, arguments)

                messages.append({"role": "tool", "tool_name": name, "content": result})

    return "The agent reached its tool-call limit. Review the tool configuration or increase MAX_AGENT_STEPS."


async def interactive() -> None:
    print("AI DevOps Assistant (type 'exit' to stop)")
    print(f"Model={settings.chat_model} | Kubernetes mode={'mock' if settings.kube_mock else 'live'}")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        try:
            print("\nAssistant:", await answer(question))
        except Exception as exc:
            print(f"\nError: {exc}")


if __name__ == "__main__":
    asyncio.run(interactive())
