import asyncio
import os

from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

PLUGIN_ROOT = Path(__file__).resolve().parents[1]


async def main():

    workspace = os.environ["ECR_TARGET_WORKSPACE"]

    transport = StdioTransport(
        command="uv",
        args=[
            "run",
            "--project",
            str(PLUGIN_ROOT),
            "--locked",
            "--no-sync",
            "--offline",
            "python",
            str(PLUGIN_ROOT / "mcp_server" / "server.py"),
        ],
        env={
            **os.environ,
            "ECR_TARGET_WORKSPACE": workspace,
        },
    )

    async with Client(transport) as client:

        tools = await client.list_tools()

        print("Available MCP tools:")

        for tool in tools:
            print(f" - {tool.name}")

        result = await client.call_tool(
            "ping",
            {},
        )

        print("\nPing result:")
        print(result)

        result = await client.call_tool(
            "detect_projects",
            {},
        )

        print("\nDetected projects:")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
