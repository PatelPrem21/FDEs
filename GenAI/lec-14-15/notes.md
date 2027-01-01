# MCP (Lectures 14 and 15)

**MCP** = Model Context Protocol. It is one standard way to connect AI apps to tools and data. I write a server once, and any app that speaks MCP can use it.

- **Server:** offers the tools and runs them. Mine keeps a task list.
- **Client:** lives inside my app and talks to the server.

## The 3 parts

| Part | What it is | Who chooses |
| --- | --- | --- |
| Tool | An action, like `create_task` | The AI |
| Resource | Information to read, like my planning rules | The app |
| Prompt | A ready-made message, like `plan_day` | The user |

## How the client uses tools

```python
async with Client("http://127.0.0.1:8081/mcp") as mcp:
    tools = await mcp.list_tools()
    result = await mcp.call_tool("create_task", {"title": "Study MCP"})
```

1. `list_tools` asks the server what it has.
2. My app gives that list to Claude.
3. Claude picks a tool. It doesn't run it.
4. `call_tool` asks the server to run it.
5. The result goes back to Claude, and Claude answers.

**Remember:** start the server first. A new tool on the server needs no change in the client.
