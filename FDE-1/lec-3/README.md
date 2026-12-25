# Lecture 3: Calling Claude, first from Postman, then from an app

The course builds this app in Java with OpenAI. This version uses Python, FastAPI and the Claude API.

- `main.py`: the app
- `fastapi_practice.py`: first FastAPI routes, written before this lecture

## Step 1: Postman → Claude API

Send `POST https://api.anthropic.com/v1/messages` with these headers:

| Key | Value |
|---|---|
| `x-api-key` | your API key |
| `anthropic-version` | `2023-06-01` |
| `content-type` | `application/json` |

And this JSON body:

```json
{
  "model": "claude-sonnet-5-6",
  "max_tokens": 1024,
  "messages": [{"role": "user", "content": "Explain Docker in 2 lines"}]
}
```

This works, but whoever sends the request needs the API key.

## Step 2: Postman → FastAPI app → Claude API

Now the app keeps the key, so Postman does not need it.

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Create one file named `.env` in the main `FDEs` folder, with this line: `ANTHROPIC_API_KEY=your-key-here`. Every lecture uses this same file.
2. In this folder, start the app: `uv run fastapi dev main.py`
3. In Postman, send `POST http://127.0.0.1:8000/api/chat` with this JSON:

```json
{"text": "Explain Docker in 2 lines"}
```

## The problem: no history

Each request is separate. Send these two, one after the other:

```json
{"text": "My name is Prem"}
```
```json
{"text": "What is my name?"}
```

Claude can't answer the second one, because the app sends only the newest message. Lecture 4 fixes this.

Course: [Coder Army, Forward Deployed Engineer Full Course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course)
