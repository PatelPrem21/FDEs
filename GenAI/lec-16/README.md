# Lecture 16: Ask about an image, audio or video

A web page where I upload a file and ask Claude a question about it. Claude's API takes text and images, but not audio or video, so the server prepares each type first.

## How each type is handled

| Type | What the server does | What Claude gets |
| --- | --- | --- |
| Image | Turns the bytes into base64 text | The image |
| Audio | Whisper writes down the words | Text only |
| Video | Takes one frame every 2 seconds (about 15 at most), and Whisper writes down the words | The frames with their times, and the text |

Whisper is an open-source speech-to-text model. It runs on my own computer.

## Files

- `main.py`: the server, with one function for each step
- `index.html`: the upload page
- `how-it-works.html`: an animation of the three paths (download it and open it in a browser)
- `notes.md`: my one-page notes

## Run it

You need [uv](https://docs.astral.sh/uv/), and `ANTHROPIC_API_KEY` in the `.env` file in the main `FDEs` folder.

1. In this folder, download the Whisper model once (about 150 MB):

   ```bash
   uv run python -c "from faster_whisper import WhisperModel; WhisperModel('base')"
   ```

2. Start the app:

   ```bash
   uv run uvicorn main:app --reload
   ```

3. Open http://127.0.0.1:8000, choose a file and ask a question.

The terminal prints what Whisper heard and how many frames were sent. If an answer is wrong, this shows whether Whisper or Claude made the mistake.

## Limits

- Images: JPG, PNG, WebP or GIF, up to 7 MB. iPhone HEIC photos don't work.
- Audio: only the words reach Claude, not the tone of voice or other sounds.
- Video: anything that happens between two frames is missed, so short videos work best.
- `av` stays below version 19, because a newer version crashed with Whisper.

Course: [Coder Army, Forward Deployed Engineer Full Course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course)
