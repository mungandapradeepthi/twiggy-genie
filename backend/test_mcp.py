
import asyncio
from getpass import getpass
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    token = getpass("Enter your Twiggy bearer token: ")

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with streamablehttp_client(
        "http://127.0.0.1:8001/mcp",
        headers=headers
    ) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            print("\nConnected to Twiggy Genie MCP!")

            result = await session.list_tools()

            print("\nAvailable MCP tools:")
            for tool in result.tools:
                print("-", tool.name)


if __name__ == "__main__":
    asyncio.run(main())
