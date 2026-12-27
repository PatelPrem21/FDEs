import httpx
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()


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

messages = [{"role": "user", "content": input("You: ")}]

# THE AGENT LOOP: the same for any number of tools
for step in range(5):
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1500,
        system="You are a helpful assistant. Use your tools for maths, weather and currency. Never guess those. Reply in 1-3 lines.",
        tools=TOOLS,
        messages=messages,
    )

    if response.stop_reason != "tool_use":
        break   # Claude has its answer

    messages.append({"role": "assistant", "content": response.content})

    results = []
    for block in response.content:
        if block.type == "tool_use":
            print("Claude asks for:", block.name, block.input)
            try:
                result = str(TOOL_FUNCTIONS[block.name](**block.input))
            except Exception as error:
                result = f"Tool failed: {error}"
            print("Python returns:", result)
            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": result,
            })
    messages.append({"role": "user", "content": results})

for block in response.content:
    if block.type == "text":
        print("Claude:", block.text)