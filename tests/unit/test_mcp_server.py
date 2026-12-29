import asyncio

from fastmcp import Client

from mcp_server.server import mcp


def test_mcp_tool_discovery():

    async def execute():

        async with Client(mcp) as client:

            tools = await client.list_tools()

            names = {tool.name for tool in tools}

            assert "ping" in names
            assert "detect_projects" in names
            assert "format_file" in names
            assert "validate_project" in names

    asyncio.run(execute())


def test_mcp_ping():

    async def execute():

        async with Client(mcp) as client:

            result = await client.call_tool(
                "ping",
                {},
            )

            assert result.is_error is False

            assert result.data["status"] == "healthy"

    asyncio.run(execute())


def test_mcp_format_blocked_in_normal_mode(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setenv(
        "ECR_TARGET_WORKSPACE",
        str(tmp_path),
    )

    monkeypatch.setenv("ECR_MODE", "normal")

    monkeypatch.delenv(
        "ECR_AUDIT_LOG",
        raising=False,
    )

    async def execute():

        async with Client(mcp) as client:

            result = await client.call_tool(
                "format_file",
                {"file_path": "app.py"},
            )

            assert result.data["status"] == "blocked"

    asyncio.run(execute())
