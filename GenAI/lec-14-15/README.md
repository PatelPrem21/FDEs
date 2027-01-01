# Lectures 14 and 15: MCP

A small task manager that Claude can use over MCP (Model Context Protocol). The server keeps the task list. The client connects to it, finds out what it offers, and uses it.

## What the server offers

| Part | Who chooses it | In this project |
| --- | --- | --- |
| Tools | The AI | `create_task`, `list_tasks`, `complete_task` |
| Resource | The app | `task://guidelines`: four rules for planning tasks |
| Prompt | The user | `plan_day`: asks for a plan for the hours I have today |

## Files

- `server.py`: the MCP server, at http://127.0.0.1:8081/mcp
- `client.py`: tries each part once, without AI, and prints the results
- `chat.py`: a chat in the terminal, where Claude uses the tools
- `notes.md`: my one-page notes

## Run it

You need [uv](https://docs.astral.sh/uv/). `chat.py` also needs `ANTHROPIC_API_KEY` in the `.env` file in the main `FDEs` folder. `client.py` needs no key.

1. In the first terminal, start the server and leave it running:

   ```bash
   uv run server.py
   ```

2. In a second terminal, in this same folder, test the server:

   ```bash
   uv run client.py
   ```

3. Or chat with Claude:

   ```bash
   uv run chat.py
   ```

   Try `Add a task: finish my notes`, then `/plan 3` to plan a day with 3 free hours. Type `exit` to stop.

The tasks are only in memory, so they are gone when the server stops.

Course: [Coder Army, Forward Deployed Engineer Full Course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course)
