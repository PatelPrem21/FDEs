import asyncio
from xml.parsers.expat import model
import json
from fastapi.responses import FileResponse, StreamingResponse
import anthropic
from anthropic.types import Message
from dotenv import load_dotenv
from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

load_dotenv()  # reads your key from the .env file

app = FastAPI()
client = anthropic.AsyncAnthropic()  # finds ANTHROPIC_API_KEY by itself

SYSTEM_PROMPT = """\
You are a customer-support executive for our
Food ordering app named Tomato.

Your job is to identify the customer's main
problem and urgency. Answer them related to there query in 1-2 lines.

Use professional language. If user has an issue,
use words like I understand your frustration,
I am really sorry for your trouble etc.

Do not answer any other question which is not
related to Ordering Food query, refund query,
order tracking status query or company policy query.
"""

class Message(BaseModel):
    session_id: str      # new
    text: str

histories: dict[str, list[dict[str, str]]] = {}
history_lock = asyncio.Lock()

@app.get("/")
async def page():
    return FileResponse("index.html")

@app.post("/api/chat")
async def chat(message: Message):
    history = histories.setdefault(message.session_id, [])   # creates history
    user_message = {"role": "user", "content": message.text}
    conversation = history + [user_message]

    async def send_pieces():
        full_reply = ""

        async with client.messages.stream(
            model="claude-haiku-5-5",
            max_tokens=1500,
            # system=SYSTEM_PROMPT,
            messages=conversation,
        ) as stream:
            async for text in stream.text_stream:
                full_reply += text
                yield f"data: {json.dumps({'text': text})}\n\n"

        if full_reply:
            history.append(user_message)
            history.append({"role": "assistant", "content": full_reply})

    return StreamingResponse(send_pieces(), media_type="text/event-stream")