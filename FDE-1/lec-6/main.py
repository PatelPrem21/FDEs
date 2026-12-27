import asyncio
import json

import anthropic
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

load_dotenv()  # reads your key from the .env file

app = FastAPI()
client = anthropic.AsyncAnthropic()  # finds ANTHROPIC_API_KEY by itself

MAX_STEPS = 5   # the most times we call Claude for one question

SYSTEM_PROMPT = """\
You are a helpful assistant.
Use your tools for maths, weather and currency. Never guess those.
Reply in 1-3 lines.
"""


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


# PART 4: run one tool
async def run_tool(name, tool_input):
    try:
        # The tools wait for websites. A separate thread does the waiting,
        # so the server can still answer other people.
        return str(await asyncio.to_thread(TOOL_FUNCTIONS[name], **tool_input))
    except Exception as error:
        return f"Tool failed: {error}"   # Claude reads this and can explain it


# PART 5: the API
class Message(BaseModel):
    session_id: str
    text: str

histories: dict[str, list[dict]] = {}

@app.get("/")
async def page():
    return FileResponse("index.html")

@app.post("/api/chat")
async def chat(message: Message):
    history = histories.setdefault(message.session_id, [])   # creates history

    async def send_pieces():
        # Everything from this one question: the question, tool requests, tool results, answer
        new_messages = [{"role": "user", "content": message.text}]

        # THE AGENT LOOP: same as agent_test.py, but streaming
        for step in range(MAX_STEPS):
            last_step = step == MAX_STEPS - 1

            async with client.messages.stream(
                model="claude-haiku-5-5",
                max_tokens=1500,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                tool_choice={"type": "none" if last_step else "auto"},   # last step: must answer
                messages=history + new_messages,
            ) as stream:
                async for text in stream.text_stream:
                    yield f"data: {json.dumps({'text': text})}\n\n"
                response = await stream.get_final_message()

            new_messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason != "tool_use":
                break   # Claude has its answer

            results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = await run_tool(block.name, block.input)
                    yield f"data: {json.dumps({'tool': block.name, 'input': block.input, 'result': result})}\n\n"
                    results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })
            new_messages.append({"role": "user", "content": results})

        # Save only if it ended with text. A tool request without its result
        # in the history would make every later call fail.
        if response.content and response.content[-1].type == "text":
            history.extend(new_messages)

    return StreamingResponse(send_pieces(), media_type="text/event-stream")
