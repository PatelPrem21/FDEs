# Prem's Assistant

A chat web page that talks to Claude. It joins lectures 3 to 6 together: an API, chat history, streaming and tools, now with a real frontend.

- Replies appear as if someone is typing them.
- It remembers the chat, so follow-up questions work.
- It has three tools: a calculator, live weather and currency conversion. The page shows when one is used.
- **New chat** starts again with an empty history.

## Run it

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Create one file named `.env` in the main `FDEs` folder, with this line: `ANTHROPIC_API_KEY=your-key-here`
2. In this folder, start the app: `uv run fastapi dev main.py`
3. Open http://127.0.0.1:8000

## How it works

1. The page sends your message and a `session_id` to `POST /api/chat`.
2. The server adds your message to that session's history and sends it all to Claude.
3. If Claude asks for a tool, the server runs that Python function and sends the result back, then Claude carries on.
4. Claude's reply comes back in pieces, and the server passes each one on straight away.
5. The page puts the pieces in a queue and shows a few letters at a time.
6. When the reply is complete, the server saves everything from that question in the history: the question, the tool requests and results, and the answer.

The API key stays on the server. The browser never sees it.

To make a different bot, change `SYSTEM_PROMPT` in `main.py`.

## Keeping the cost small

Every visitor uses my API credit, so the server has limits. They are all at the top of `main.py`:

- It uses Claude Haiku 5.5, the cheapest Claude model, with thinking switched off.
- Each call to Claude writes at most 400 tokens (about 200 words), and a message is at most 500 letters.
- One question makes at most 5 calls to Claude, because each tool step is another call.
- Only the last 3 questions of a chat, with their answers, are sent to Claude.
- Each visitor gets 20 messages a day, and everyone together gets 300.

A monthly spend limit in the Claude Console is the final safety net.

## Deploy on Render

Create a **Web Service** from this repo with these settings:

| Setting | Value |
| --- | --- |
| Root Directory | `FDE-1/prems-assistant` |
| Language | Python 3 |
| Build Command | `uv sync --frozen` |
| Start Command | `uv run --frozen fastapi run main.py --host 0.0.0.0 --port $PORT` |
| Compute plan | Free |
| Environment variable | `ANTHROPIC_API_KEY`, typed in on Render and never saved in this repo |

## Limits

- Chats and message counts are kept in memory, so they are lost when the server restarts.
- On Render's free plan the app sleeps after 15 quiet minutes, and the next visitor waits about a minute.
- Visitors are counted by internet address, so people on the same network share one limit.
