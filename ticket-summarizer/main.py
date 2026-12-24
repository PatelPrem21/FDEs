import asyncio
from xml.parsers.expat import model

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

@app.post("/api/chat")
async def chat(message: Message):
    history = histories.setdefault(message.session_id, [])
    user_message = {"role": "user", "content": message.text}
    conversation = history + [user_message]
    print("SENDING:", conversation)

    api_response = await client.messages.create(
        model="claude-sonnet-5-6",
        max_tokens=200,
        system=SYSTEM_PROMPT,
        messages=conversation,
    )
    reply = "".join(block.text for block in api_response.content if block.type == "text")
    if not reply:
            raise HTTPException(status_code=502, detail="Claude returned no text.")

        # save both sides, only after the call worked
    history.append({"role": "user", "content": message.text})
    history.append({"role": "assistant", "content": reply})

    return {"reply": reply, "saved_messages": len(history)}