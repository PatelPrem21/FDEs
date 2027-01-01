from mcp.server import MCPServer

mcp = MCPServer("task-server")
tasks = []


# TOOLS: actions. The AI decides when to use them.
@mcp.tool()
def create_task(title: str) -> str:
    """Create a new task."""
    tasks.append(title)
    return f"Task created: {title}"


@mcp.tool()
def list_tasks() -> list[str]:
    """List all pending tasks."""
    return tasks


@mcp.tool()
def complete_task(title: str) -> str:
    """Complete a task using its exact title."""
    if title not in tasks:
        return f"Task not found: {title}"
    tasks.remove(title)
    return f"Task completed: {title}"


# RESOURCE: information to read. Our app decides when to read it.
@mcp.resource("task://guidelines")
def guidelines() -> str:
    """Rules for planning tasks."""
    return """1. Do deep work before 12 PM.
2. Put meetings after 2 PM.
3. Finish urgent tasks the same day.
4. Maximum three high-priority tasks a day."""


# PROMPT: a ready-made message. The user chooses it.
@mcp.prompt()
def plan_day(hours: str) -> str:
    """Plan my pending tasks for today."""
    return f"Check my pending tasks with the tools. I have {hours} hours today. Give me a short, ordered plan."


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8081)