import asyncio
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import ClientSession
import os

async def test_server():
    # 1. Use the strict StdioServerParameters object
    server_params = StdioServerParameters(
        command="python",
        args=["-u", "main.py"],
        env=os.environ.copy() # Inherit the current environment
    )
    
    # 2. Connect to your server over STDIO using the params object
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("✅ Connected to i2b2 MCP Server")
            
            # 3. List available tools
            tools = await session.list_tools()
            print("\n🛠️  Available Tools:")
            for tool in tools.tools:
                print(f" - {tool.name}: {tool.description}")
            
            # 4. Test the tool execution
            print("\n🚀 Testing load_concept_dictionary...")
            result = await session.call_tool(
                "load_concept_dictionary", 
                arguments={
                    "file_path": "/fake/path/ontology.csv", 
                    "project_id": "demo_project"
                }
            )
            print(f"\nResult:\n{result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(test_server())