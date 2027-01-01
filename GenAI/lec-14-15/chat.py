import asyncio

import anthropic
from dotenv import find_dotenv, load_dotenv
from mcp import Client

load_dotenv(find_dotenv())
claude = anthropic.AsyncAnthropic()
MCP_URL = "http://127.0.0.1:8081/mcp"


# The agent loop from lecture 6, but the tools now come from the MCP server
async def ask_claude(mcp, message, rules=""):
    listed = await mcp.list_tools()
    tools = [
        {"name": t.name, "description": t.description, "input_schema": t.input_schema}
        for t in listed.tools
    ]
    messages = [{"role": "user", "content": message}]

    for _ in range(10):                                   # stop after 10 rounds
        response = await claude.messages.create(
            model="claude-haiku-5-5",
            max_tokens=1500,
            system="You are a task assistant. Follow these rules:\n" + rules,
            tools=tools,
            messages=messages,
        )
        if response.stop_reason != "tool_use":            # no tool needed: final answer
            return "".join(b.text for b in response.content if b.type == "text")

        messages.append({"role": "assistant", "content": response.content})
        results = []
        for block in response.content:
            if block.type == "tool_use":
                print("  [tool]", block.name, block.input)
                result = await mcp.call_tool(block.name, block.input)   # the MCP server runs it
                text = "\n".join(c.text for c in result.content if c.type == "text")
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": text or "(empty)"})
        messages.append({"role": "user", "content": results})

    return "Stopped: too many tool calls."


# Normal chat: uses the RESOURCE + the TOOLS
async def chat(message):
    async with Client(MCP_URL) as mcp:
        resource = await mcp.read_resource("task://guidelines")
        return await ask_claude(mcp, message, resource.contents[0].text)


# Plan my day: uses the PROMPT + RESOURCE + TOOLS
async def plan(hours):
    async with Client(MCP_URL) as mcp:
        resource = await mcp.read_resource("task://guidelines")
        prompt = await mcp.get_prompt("plan_day", {"hours": hours})
        return await ask_claude(mcp, prompt.messages[0].content.text, resource.contents[0].text)


async def main():
    while True:
        text = input("\nYou: ")
        if text == "exit":
            break
        if text.startswith("/plan"):                      # example: /plan 3
            print("Claude:", await plan(text.removeprefix("/plan").strip() or "3"))
        else:
            print("Claude:", await chat(text))


if __name__ == "__main__":
    asyncio.run(main())