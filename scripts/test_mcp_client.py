from __future__ import annotations

import asyncio

from app.mcp_client import KubernetesMCPClient


async def main() -> None:
    async with KubernetesMCPClient() as client:
        tools = await client.ollama_tools()
        print("Available MCP tools:")
        for tool in tools:
            print("-", tool["function"]["name"])
        print("\nserver_info result:")
        print(await client.call("server_info", {}))


if __name__ == "__main__":
    asyncio.run(main())
