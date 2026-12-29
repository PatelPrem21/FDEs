# Lecture 6: AI agents and tools

Claude on its own can only write text. It cannot look up today's weather, and it can get maths wrong. This version gives it three tools, so it can ask my Python code for real answers.

- **Tool**: a Python function that Claude is allowed to ask for.
- **Agent**: Claude in a loop. It asks for a tool, reads the result, and repeats until it can answer.

| Tool | What it does | Where the answer comes from |
| --- | --- | --- |
| `calculator` | Add, subtract, multiply, divide | Python |
| `get_weather` | Current temperature in a city | [Open-Meteo](https://open-meteo.com), no key needed |
| `convert_currency` | Convert money at the latest daily rate | [Frankfurter](https://frankfurter.dev), no key needed |

## Files

- `agent_test.py`: the agent in the terminal. It answers one question and stops.
- `main.py`: the same agent as an API, with streaming and a history for each `session_id`
- `index.html`: a small test page
- `stream_test.py`: the streaming test from [lecture 5](../lec-5)

## Run it

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Create one file named `.env` in the main `FDEs` folder, with this line: `ANTHROPIC_API_KEY=your-key-here`. Every lecture uses this same file.
2. In this folder, start the app: `uv run fastapi dev main.py`
3. Open http://127.0.0.1:8000, or use Postman.

In Postman, send a `POST` to `http://127.0.0.1:8000/api/chat` with this JSON body:

```json
{
  "session_id": "prem",
  "text": "What is the weather in Dublin and Mumbai?"
}
```

Then ask "Which one is warmer?" with the same `session_id`. It remembers. With a different `session_id`, it starts fresh.

## How it works

1. The app sends Claude the question and a description of each tool.
2. Claude either answers, or stops with `stop_reason: "tool_use"` and says which tool it wants and with what input. Claude never runs the code itself.
3. The app runs that Python function and sends the result back.
4. Steps 2 and 3 repeat, up to 5 calls to Claude per question. On the last call tools are switched off, so Claude must answer.
5. The history keeps the tool requests and results too, not only the text.

If a tool fails, Claude gets the error as the result and can explain it.

The reply is a stream of lines. A tool line looks like `data: {"tool": "get_weather", "input": {"city": "Dublin"}, "result": "..."}` and a text line looks like `data: {"text": "Dublin is"}`.

Next: [Prem's Assistant](../prems-assistant) has the same three tools in a real chat page.

Course: [Coder Army, Forward Deployed Engineer Full Course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course)
