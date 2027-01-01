import asyncio

from mcp import Client


async def main():
    async with Client("http://127.0.0.1:8081/mcp") as mcp:
        # 1. Discover: what does the server offer?
        tools = await mcp.list_tools()
        print("Tools:", [tool.name for tool in tools.tools])

        # 2. Tool: do something
        result = await mcp.call_tool("create_task", {"title": "Study MCP"})
        print("Tool:", result.content[0].text)

        # 3. Resource: read something
        rules = await mcp.read_resource("task://guidelines")
        print("Resource:", rules.contents[0].text)

        # 4. Prompt: get a ready-made message
        prompt = await mcp.get_prompt("plan_day", {"hours": "3"})
        print("Prompt:", prompt.messages[0].content.text)


asyncio.run(main())