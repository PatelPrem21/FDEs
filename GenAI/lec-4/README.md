# Lecture 4: A chatbot with memory

A customer support chatbot for a food ordering app called Tomato. The lecture 3 app had no history, so it forgot every message. This version adds:

- **Memory:** the app saves the chat and sends all of it to Claude with every request.
- **A system prompt:** rules that keep the bot on food orders, refunds, tracking and company policy.
- **Separate chats:** each `session_id` has its own history, so one customer cannot see another's details.

## Run it

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Create one file named `.env` in the main `FDEs` folder, with this line: `ANTHROPIC_API_KEY=your-key-here`. Every lecture uses this same file.
2. In this folder, start the app: `uv run fastapi dev main.py`
3. In Postman, send these to `POST http://127.0.0.1:8000/api/chat`, in order:

```json
{"session_id": "asha", "text": "Hi, I'm Asha. My order #4521 to 12 Park Street is late."}
```
```json
{"session_id": "ravi", "text": "Can you remind me of my name, order number and delivery address?"}
```

Ravi should not get any of Asha's details.

## Limits

- Chats are kept in memory, so they are lost when the app restarts.
- Anyone can type any `session_id`. A real app would take it from a login.

## Notes

- **Context:** an LLM does not keep message history between API calls, so the app has to save it and send it.
- **User role:** what the customer says.
- **Assistant role:** what the model replied before.
- **System role:** sets the role, behaviour, task and constraints.
- **Context window:** the limit of tokens an LLM can work with at once. It covers the system prompt, the history, the new message and the reply.
- **Streaming:** the user gets the answer word by word as it is generated, so they don't have to wait for all of it. This app does not stream yet.
- **Hallucination:** an LLM sounds confident even when it is wrong. RAG, checking the output and guardrails help reduce it.

Course: [Coder Army, Forward Deployed Engineer Full Course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course)
