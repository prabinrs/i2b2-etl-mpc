import asyncio
import argparse
import os
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import ClientSession


async def run_tool(file_path: str, project_id: str):
    server_params = StdioServerParameters(
        command="python",
        args=["-u", "main.py"],
        env=os.environ.copy(),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("Connected to MCP server over STDIO")
            result = await session.call_tool(
                "load_concept_dictionary",
                arguments={"file_path": file_path, "project_id": project_id},
            )
            print("Result:\n", result.content[0].text)


def main():
    parser = argparse.ArgumentParser(description="CLI client for MCP server (STDIO)")
    parser.add_argument("file_path", help="Absolute path to concept CSV")
    parser.add_argument("project_id", help="i2b2 project id")
    args = parser.parse_args()

    asyncio.run(run_tool(args.file_path, args.project_id))


if __name__ == "__main__":
    main()
