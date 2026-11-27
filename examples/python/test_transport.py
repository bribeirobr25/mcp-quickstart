"""Local integration check against the running MCP server."""
import asyncio
import json
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    async with streamablehttp_client("http://127.0.0.1:8765/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            assert [tool.name for tool in tools.tools] == ["ping"]
            proofs = []
            for _ in range(2):
                result = await session.call_tool("ping", {})
                assert not result.isError
                data = result.structuredContent
                if not data:
                    data = json.loads(result.content[0].text)
                assert data["status"] == "PONG"
                proofs.append(data["proof_id"])
                print(json.dumps(data))
            assert proofs[0] != proofs[1]
            print("Local MCP transport check passed.")


if __name__ == "__main__":
    asyncio.run(main())
