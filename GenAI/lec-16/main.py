import base64
import io

import anthropic
import av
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


# Video -> a few frames (with their times) + the words
def watch(data):
    blocks = []
    with av.open(io.BytesIO(data)) as video:
        has_sound = len(video.streams.audio) > 0
        seconds = (video.duration or 0) / 1_000_000
        gap = max(2, seconds / 15)                     # one frame every 2 seconds, about 15 at most
        next_time = 0

        for frame in video.decode(video=0):
            if frame.time < next_time or len(blocks) >= 30:
                continue                               # skip this frame
            image = frame.to_image().rotate(frame.rotation, expand=True)     # phone videos can be sideways
            image.thumbnail((800, 800))                # smaller = cheaper
            photo = io.BytesIO()
            image.save(photo, "JPEG")
            blocks.append({"type": "text", "text": f"Frame at {frame.time:.0f} seconds:"})
            blocks.append(image_block(photo.getvalue(), "image/jpeg"))
            next_time += gap

    words = listen(data) if has_sound else ""
    print("Frames sent:", len(blocks) // 2)
    blocks.append({"type": "text", "text": f"Words in the video: {words or '(none)'}"})
    return blocks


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
    elif kind.startswith("audio/"):
        words = listen(data)
        if not words:
            raise HTTPException(400, "Whisper heard no words in this file.")
        blocks = [{"type": "text", "text": f"Words from the audio file:\n{words}"}]
    elif kind.startswith("video/"):
        blocks = watch(data)
    else:
        raise HTTPException(400, f"We can't read this file type yet: {kind}")

    blocks.append({"type": "text", "text": question})
    return {"answer": ask_claude(blocks)}
