from contextlib import AsyncExitStack
from typing import Any

from mcp import ClientSession, StdioServerParameters, stdio_client, Tool


class MCPClient:
    def __init__(self):
        self.session: ClientSession | None = None
        self.exit_stack = AsyncExitStack()

    async def initialize(self):
        import mcp_server
        mcp_server_params = StdioServerParameters(command="uv", args=["run", mcp_server.__file__])
        stdin, stdout = await self.exit_stack.enter_async_context(stdio_client(mcp_server_params))
        self.session = await self.exit_stack.enter_async_context(ClientSession(stdin, stdout))
        await self.session.initialize()
        tools = await self.list_tools()
        print(f"Connected to MCP server with tools: {[tool.name for tool in tools]}")

    async def list_tools(self) -> list[Tool]:
        response = await self.session.list_tools()
        return response.tools

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> str:
        result = await self.session.call_tool(name, arguments)
        return result.content[0].text

    async def cleanup(self):
        """Clean up resources"""
        await self.exit_stack.aclose()
