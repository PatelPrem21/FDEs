import base64
import io

import anthropic
from dotenv import find_dotenv, load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from faster_whisper import WhisperModel

load_dotenv(find_dotenv())
claude = anthropic.Anthropic()
app = FastAPI()
whisper = WhisperModel("base", compute_type="int8")     # int8 = smaller and faster

IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"]
MAX_IMAGE = 7 * 1024 * 1024                    # 7 MB (base64 makes it about 10 MB, Claude's limit)


# Image -> the block that Claude understands
def image_block(data, media_type):
    text = base64.b64encode(data).decode()     # bytes -> letters
    return {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": text}}

# Audio -> the words that were said
def listen(data):
    parts, info = whisper.transcribe(io.BytesIO(data), vad_filter=True)    # vad_filter skips silence
    text = " ".join(part.text.strip() for part in parts)
    print("Whisper heard:", info.language, "|", text)
    return text


def ask_claude(blocks):
    response = claude.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1500,
        messages=[{"role": "user", "content": blocks}],
    )
    return "".join(b.text for b in response.content if b.type == "text")


@app.get("/")
def page():
    return FileResponse("index.html")



@app.post("/ask")
def ask(question: str = Form(...), file: UploadFile = File(...)):
    data = file.file.read()
    kind = file.content_type or ""

    if kind in IMAGE_TYPES:
        if len(data) > MAX_IMAGE:
            raise HTTPException(400, "This image is too big. The limit is 7 MB.")
        blocks = [image_block(data, kind)]
    elif kind == "audio/wav" or kind == "audio/mp3":
        text = listen(data)
        blocks = [{"type": "text", "text": text}]
    else:
        raise HTTPException(400, f"We can't read this file type yet: {kind}")

    blocks.append({"type": "text", "text": question})
    return {"answer": ask_claude(blocks)}