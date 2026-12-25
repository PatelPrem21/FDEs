from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

full_reply = ""

with client.messages.stream(
    model="claude-haiku-5-5",      # was claude-sonnet-5-6
    max_tokens=1500,               # was 4000, about 1000 words
    system="Reply in 10 to 1000 words. Keep it as short as the question allows.",   # new
    messages=[{"role": "user", "content": "Tell me a short story about Dublin"}],
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)   # show this piece now
        full_reply += text                # and keep it

print("\n\nSaved", len(full_reply), "characters")