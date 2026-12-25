import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

load_dotenv()  # reads your key from the .env file

app = FastAPI()
client = anthropic.AsyncAnthropic()  # finds ANTHROPIC_API_KEY by itself


class Message(BaseModel):
    text: str


@app.post("/api/chat")
async def chat(message: Message):
    api_response = await client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1500,
        system="Reply in 10 to 1000 words. Keep it as short as the question allows.",
        messages=[{"role": "user", "content": message.text}],
    )
    reply = "".join(block.text for block in api_response.content if block.type == "text")
    return {"reply": reply}
