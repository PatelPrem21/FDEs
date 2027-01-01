# Images, audio and video (Lecture 16)

**Multimodal** = an AI that works with more than text.

**Main idea:** everything is cut into small pieces, and each piece becomes numbers. Text is cut into tokens, an image into small squares, and sound into very short parts.

Claude's API takes **text and images**. It doesn't take audio or video, so my server changes those first.

## The 3 paths

| File | What my server does | Claude gets |
| --- | --- | --- |
| Image | bytes → base64 | The image |
| Audio | Whisper → words | Text |
| Video | A few frames + Whisper | Images and text |

- **Base64** writes the image as letters, so it fits in JSON. It only carries the image. Claude sees the picture, not the letters.
- **Whisper** turns speech into text. The tone of voice is lost.
- **Frame** = one photo from the video. I send one every 2 seconds, with its time.

## One message, two blocks

```python
blocks = [
    image_block(data, "image/png"),
    {"type": "text", "text": "What is the total?"},
]
```

**Remember:** if something happens between two frames, Claude misses it. If an answer is wrong, first check what Whisper heard.
