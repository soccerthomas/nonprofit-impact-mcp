
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BASE_DIR = Path(__file__).resolve().parent

server_params = StdioServerParameters(
    command=str(Path(sys.executable).parent / "mcp"),
    args=["run", str(BASE_DIR / "server.py")]
)


async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            print("Connected successfully!")

            tools = await session.list_tools()
            print("\nAvailable tools:")
            for tool in tools.tools:
                print(tool.name)

            result = await session.call_tool(
                "cost_per_beneficiary",
                arguments={
                    "expenses": 12000,
                    "beneficiaries": 300
                }
            )

            print("\nTool result:")
            print(result.content)

            resources = await session.list_resources()
            print("\nResources:")
            for resource in resources.resources:
                print(resource.uri)

            prompts = await session.list_prompts()
            print("\nPrompts:")
            for prompt in prompts.prompts:
                print(prompt.name)


if __name__ == "__main__":
    asyncio.run(main())
