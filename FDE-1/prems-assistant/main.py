import json
from datetime import datetime, timezone
from uuid import UUID

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

load_dotenv()  # reads your key from the .env file

app = FastAPI()
client = anthropic.AsyncAnthropic()  # finds ANTHROPIC_API_KEY by itself

# Every visitor spends my API credit, so these limits keep the cost small.
MODEL = "claude-haiku-5-5"       # the cheapest Claude model
MAX_REPLY_TOKENS = 400           # about 200 words
MAX_MESSAGE_LETTERS = 500        # longest message a visitor can send
MAX_HISTORY = 6                  # old messages sent to Claude (3 questions + 3 replies)
MAX_CHATS = 500                  # chats kept in memory
VISITOR_DAILY_LIMIT = 20         # messages per visitor per day
TOTAL_DAILY_LIMIT = 300          # messages per day from everyone together

# To turn this into a different bot, change only this text.
SYSTEM_PROMPT = """\
You are Prem's Assistant, a friendly general assistant on a public web page.
You are an AI, not Prem, and you have no information about Prem.

Reply in 10 to 150 words. Keep it as short as the question allows.
Write in plain text, without Markdown symbols such as ** or #.
If you are not sure about something, say so.
"""

class Message(BaseModel):
    session_id: UUID     # a long random id, so nobody can guess another chat
    text: str = Field(min_length=1, max_length=MAX_MESSAGE_LETTERS)

histories: dict[UUID, list[dict[str, str]]] = {}
messages_today: dict[str, int] = {}   # visitor address -> number of messages
current_day = None

def get_visitor(request: Request) -> str:
    # On Render, the real visitor's address is in this header.
    # On my own computer there is no header, so use the direct address.
    return request.headers.get("cf-connecting-ip") or request.client.host

def check_limits(visitor: str):
    global current_day
    today = datetime.now(timezone.utc).date()
    if today != current_day:      # a new day: start counting again
        current_day = today
        messages_today.clear()

    if sum(messages_today.values()) >= TOTAL_DAILY_LIMIT:
        raise HTTPException(429, "The assistant has reached its limit for today. Please come back tomorrow.")
    if messages_today.get(visitor, 0) >= VISITOR_DAILY_LIMIT:
        raise HTTPException(429, f"You have used your {VISITOR_DAILY_LIMIT} messages for today. Please come back tomorrow.")

    messages_today[visitor] = messages_today.get(visitor, 0) + 1

def get_history(session_id: UUID) -> list[dict[str, str]]:
    if session_id not in histories and len(histories) >= MAX_CHATS:
        oldest = next(iter(histories))
        del histories[oldest]     # make room, so memory never fills up
    return histories.setdefault(session_id, [])   # creates history

@app.get("/")
async def page():
    return FileResponse("index.html")

@app.post("/api/chat")
async def chat(message: Message, request: Request):
    check_limits(get_visitor(request))

    history = get_history(message.session_id)
    user_message = {"role": "user", "content": message.text}
    conversation = history + [user_message]

    async def send_pieces():
        full_reply = ""

        try:
            async with client.messages.stream(
                model=MODEL,
                max_tokens=MAX_REPLY_TOKENS,
                thinking={"type": "disabled"},   # thinking also costs tokens
                system=SYSTEM_PROMPT,
                messages=conversation,
            ) as stream:
                async for text in stream.text_stream:
                    full_reply += text
                    yield f"data: {json.dumps({'text': text})}\n\n"
        except anthropic.APIError as error:
            print("Claude API error:", error)   # details stay in the server log
            yield f"data: {json.dumps({'error': 'Claude could not finish this reply. Please try again later.'})}\n\n"
            return   # a failed reply is not saved

        if full_reply:
            history.append(user_message)
            history.append({"role": "assistant", "content": full_reply})
            del history[:-MAX_HISTORY]   # keep only the newest messages
        else:
            yield f"data: {json.dumps({'error': 'Claude did not answer that. Try asking in a different way.'})}\n\n"

    return StreamingResponse(send_pieces(), media_type="text/event-stream")
