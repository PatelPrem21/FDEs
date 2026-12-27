import asyncio
import json
from datetime import datetime, timezone
from uuid import UUID

import anthropic
import httpx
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
MAX_HISTORY = 3                  # old questions sent to Claude, each with its full answer
MAX_STEPS = 5                    # the most times we call Claude for one question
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
Use your tools for maths, live weather and currency. Never guess those.
"""

# ---------- Tools (the same three as in lec-6) ----------

# PART 1: the functions (your Python does the work)
def calculator(operation, a, b):
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if operation == "divide":
        return a / b
    raise ValueError("Unknown operation")


def get_weather(city):
    # city name -> latitude and longitude
    places = httpx.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
    ).raise_for_status().json()
    if not places.get("results"):
        return f"City not found: {city}"
    place = places["results"][0]

    # latitude and longitude -> temperature
    weather = httpx.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m",
        },
    ).raise_for_status().json()
    return f"{place['name']}, {place.get('country', '')}: {weather['current']['temperature_2m']} °C"


def convert_currency(amount, from_currency, to_currency):
    data = httpx.get(
        "https://api.frankfurter.dev/v1/latest",
        params={"base": from_currency, "symbols": to_currency},
    ).raise_for_status().json()
    rate = data["rates"][to_currency]
    return f"{amount} {from_currency} = {amount * rate:.2f} {to_currency} (rate from {data['date']})"


# PART 2: the descriptions (what Claude reads)
TOOLS = [
    {
        "name": "calculator",
        "description": "Do arithmetic on two numbers. Use this for every calculation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "operation": {"type": "string", "enum": ["add", "subtract", "multiply", "divide"]},
                "a": {"type": "number"},
                "b": {"type": "number"},
            },
            "required": ["operation", "a", "b"],
        },
    },
    {
        "name": "get_weather",
        "description": "Get the current temperature in a city, in Celsius.",
        "input_schema": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "City name only, e.g. Dublin"}},
            "required": ["city"],
        },
    },
    {
        "name": "convert_currency",
        "description": "Convert money from one currency to another using the latest daily rate.",
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number"},
                "from_currency": {"type": "string", "description": "3-letter code in capitals, e.g. EUR"},
                "to_currency": {"type": "string", "description": "3-letter code in capitals, e.g. INR"},
            },
            "required": ["amount", "from_currency", "to_currency"],
        },
    },
]

# PART 3: the lookup table (tool name -> function)
TOOL_FUNCTIONS = {
    "calculator": calculator,
    "get_weather": get_weather,
    "convert_currency": convert_currency,
}

async def run_tool(name, tool_input):
    try:
        # The tools wait for websites. A separate thread does the waiting,
        # so the server can still answer other people.
        return str(await asyncio.to_thread(TOOL_FUNCTIONS[name], **tool_input))
    except Exception as error:
        return f"Tool failed: {error}"   # Claude reads this and can explain it

# ---------- The chat ----------

class Message(BaseModel):
    session_id: UUID     # a long random id, so nobody can guess another chat
    text: str = Field(min_length=1, max_length=MAX_MESSAGE_LETTERS)

# One chat is a list of turns. One turn is everything from one question:
# the question, any tool requests and results, and the answer.
histories: dict[UUID, list[list[dict]]] = {}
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

def get_history(session_id: UUID) -> list[list[dict]]:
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
    old_messages = [old for turn in history for old in turn]   # all turns in one flat list
    new_turn = [{"role": "user", "content": message.text}]

    async def send_pieces():
        full_reply = ""

        try:
            for step in range(MAX_STEPS):          # the agent loop
                last_step = step == MAX_STEPS - 1

                async with client.messages.stream(
                    model=MODEL,
                    max_tokens=MAX_REPLY_TOKENS,
                    thinking={"type": "disabled"},   # thinking also costs tokens
                    system=SYSTEM_PROMPT,
                    tools=TOOLS,
                    tool_choice={"type": "none" if last_step else "auto"},   # last step: must answer
                    messages=old_messages + new_turn,
                ) as stream:
                    async for text in stream.text_stream:
                        full_reply += text
                        yield f"data: {json.dumps({'text': text})}\n\n"
                    response = await stream.get_final_message()

                new_turn.append({"role": "assistant", "content": response.content})

                if response.stop_reason != "tool_use":
                    break   # Claude has its answer

                results = []
                for block in response.content:
                    if block.type == "tool_use":
                        yield f"data: {json.dumps({'tool': block.name})}\n\n"   # the page shows this
                        result = await run_tool(block.name, block.input)
                        results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})
                new_turn.append({"role": "user", "content": results})

                full_reply = ""   # drop "Let me check that", keep only the real answer
        except anthropic.APIError as error:
            print("Claude API error:", error)   # details stay in the server log
            yield f"data: {json.dumps({'error': 'Claude could not finish this reply. Please try again later.'})}\n\n"
            return   # a failed reply is not saved

        # Save only if it ended with text, so no tool request is left without its result.
        if full_reply and response.content[-1].type == "text":
            history.append(new_turn)
            del history[:-MAX_HISTORY]   # drops whole turns, so a tool request stays with its result
        else:
            yield f"data: {json.dumps({'error': 'Claude did not answer that. Try asking in a different way.'})}\n\n"

    return StreamingResponse(send_pieces(), media_type="text/event-stream")
