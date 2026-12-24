# FDEs

This repo holds my Forward Deployed Engineer learning and projects.

## Projects

- **ticket-summarizer**: a customer support chatbot API for a food ordering app called Tomato. It uses FastAPI and Claude, and keeps a separate chat history for each session.

### Run ticket-summarizer

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Go to the project folder: `cd ticket-summarizer`
2. Create a file named `.env` with this line: `ANTHROPIC_API_KEY=your-key-here`
3. Start the app: `uv run fastapi dev main.py`
4. Open http://127.0.0.1:8000/docs and try `POST /api/chat` with a `session_id` and a `text`.

Chat histories are kept in memory, so they are cleared when the app stops or restarts.
