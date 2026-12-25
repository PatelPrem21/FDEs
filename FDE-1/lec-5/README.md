# Lecture 5: Streaming replies

The lecture 4 chatbot made you wait for the whole answer. This version sends the answer in pieces, while Claude is still writing it.

- `main.py`: the app, with streaming and chat history
- `index.html`: a small test page
- `stream_test.py`: streaming in the terminal, without FastAPI

## Run it

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Create one file named `.env` in the main `FDEs` folder, with this line: `ANTHROPIC_API_KEY=your-key-here`. Every lecture uses this same file.
2. In this folder, start the app: `uv run fastapi dev main.py`
3. Open http://127.0.0.1:8000 and send a message.

## How it works

1. The app asks Claude for a stream instead of one finished reply.
2. It sends each piece on straight away, as a line like `data: {"text": "Hello"}`. This format is called server-sent events (SSE).
3. The page adds each piece to the screen.
4. When the reply is complete, the app saves it in the history, so follow-up questions still work.

Next: [Prem's Assistant](../prems-assistant) turns this into a real chat page.

Course: [Coder Army, Forward Deployed Engineer Full Course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course)
