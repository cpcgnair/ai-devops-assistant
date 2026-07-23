from __future__ import annotations

import json
import os
from contextlib import AsyncExitStack
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.config import settings


class KubernetesMCPClient:
    def __init__(self) -> None:
        self._stack = AsyncExitStack()
        self.session: ClientSession | None = None

    async def __aenter__(self) -> "KubernetesMCPClient":
        env = os.environ.copy()
        env["KUBE_MOCK"] = "true" if settings.kube_mock else "false"
        if settings.kube_context:
            env["KUBE_CONTEXT"] = settings.kube_context
        params = StdioServerParameters(
            command=settings.mcp_server_command,
            args=list(settings.mcp_server_args),
            env=env,
        )
        read_stream, write_stream = await self._stack.enter_async_context(stdio_client(params))
        self.session = await self._stack.enter_async_context(ClientSession(read_stream, write_stream))
        await self.session.initialize()
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self._stack.aclose()

    async def ollama_tools(self) -> list[dict[str, Any]]:
        if not self.session:
            raise RuntimeError("MCP client is not connected")
        response = await self.session.list_tools()
        return [{
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema,
            },
        } for tool in response.tools]

    async def call(self, name: str, arguments: dict[str, Any]) -> str:
        if not self.session:
            raise RuntimeError("MCP client is not connected")
        result = await self.session.call_tool(name, arguments=arguments)
        parts: list[str] = []
        for item in result.content:
            text = getattr(item, "text", None)
            if text is not None:
                parts.append(text)
            else:
                model_dump = getattr(item, "model_dump", None)
                parts.append(json.dumps(model_dump() if model_dump else str(item), default=str))
        return "\n".join(parts)
