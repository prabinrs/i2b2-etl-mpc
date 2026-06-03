import asyncio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Dict
import os

from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import ClientSession

app = FastAPI(title="MCP HTTP Wrapper")


class CallToolRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any] = {}


@app.on_event("startup")
async def startup_event():
    # Spawn the MCP server as a subprocess using STDIO and keep a session
    server_params = StdioServerParameters(
        command="python",
        args=["-u", "main.py"],
        env=os.environ.copy(),
    )

    app.state._stdio_cm = stdio_client(server_params)
    app.state._stdio_read_write = await app.state._stdio_cm.__aenter__()
    read, write = app.state._stdio_read_write

    app.state._session_cm = ClientSession(read, write)
    app.state._session = await app.state._session_cm.__aenter__()


@app.on_event("shutdown")
async def shutdown_event():
    # Cleanly close session and stdio context managers
    try:
        await app.state._session_cm.__aexit__(None, None, None)
    except Exception:
        pass
    try:
        await app.state._stdio_cm.__aexit__(None, None, None)
    except Exception:
        pass


@app.post("/call_tool")
async def call_tool(req: CallToolRequest):
    session: ClientSession = app.state._session
    try:
        result = await session.call_tool(req.tool_name, arguments=req.arguments)
        return {"result": result.content[0].text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("examples.http_wrapper:app", host="127.0.0.1", port=8000, log_level="info")
