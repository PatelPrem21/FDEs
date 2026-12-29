import re
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

session_id = input("Your session id: ").strip().lower()
if not re.fullmatch(r"[a-z0-9_-]+", session_id):
    raise SystemExit("Use only letters, numbers, - and _")

SITES = (Path("generated-sites") / session_id).resolve()   # this user's folder only
SITES.mkdir(parents=True, exist_ok=True)
print("Your websites:", ", ".join(f.name for f in SITES.iterdir() if f.is_dir()) or "none yet")


def safe_path(path):
    full = (SITES / path).resolve()
    if not full.is_relative_to(SITES):
            raise ValueError("Access outside this user's folder is not allowed")
    return full


# PART 1: the functions
def write_file(path, content):
    file = safe_path(path)
    file.parent.mkdir(parents=True, exist_ok=True)   # makes the site's folder
    file.write_text(content, encoding="utf-8")
    return f"Saved {path}"


def read_file(path):
    return safe_path(path).read_text(encoding="utf-8")


def list_files():
    files = [str(f.relative_to(SITES)) for f in SITES.rglob("*") if f.is_file()]
    return "\n".join(files) or "No files yet"


# PART 2: the descriptions
PATH = {"type": "string", "description": "Path like coffee-shop/index.html"}

TOOLS = [
    {
        "name": "write_file",
        "description": "Create a file, or replace it completely. Folders are made automatically.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": PATH,
                "content": {"type": "string", "description": "The full text of the file"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "read_file",
        "description": "Read a file that already exists.",
        "input_schema": {
            "type": "object",
            "properties": {"path": PATH},
            "required": ["path"],
        },
    },
    {
        "name": "list_files",
        "description": "List all website files created so far.",
        "input_schema": {"type": "object", "properties": {}},
    },
]

# PART 3: the lookup table
TOOL_FUNCTIONS = {
    "write_file": write_file,
    "read_file": read_file,
    "list_files": list_files,
}

SYSTEM_PROMPT = """\
You are an expert frontend developer who builds websites using your tools.

- Give every website its own folder with index.html, style.css, and script.js if needed.
- Use only HTML, CSS and plain JavaScript. Make it modern and work well on phones.
- Save the code with write_file. Do not paste code in your reply.
- To change a website, read the file first, then save the new version.
- Do not invent real facts such as reviews, prices or phone numbers. Use clear placeholders.
- For a new website, call list_files first, then use a new folder name. Never overwrite a different website.
- If it is not clear which website the user wants to change, ask them.
- When finished, say in 1-3 lines what you built and which file to open.
"""

messages = []

while True:
    request = input("\nYou (or 'quit'): ").strip()
    if request == "quit":
        break
    if not request:
        continue
    messages.append({"role": "user", "content": request})

    # THE AGENT LOOP: the same as before, with more steps
    for step in range(20):
        with client.messages.stream(
            model="claude-haiku-5-5",
            max_tokens=16000,   # website files are long
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        ) as stream:
            response = stream.get_final_message()

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            break

        results = []
        for block in response.content:
            if block.type == "tool_use":
                print("Tool:", block.name, block.input.get("path", ""))
                try:
                    result = TOOL_FUNCTIONS[block.name](**block.input)
                except Exception as error:
                    result = f"Tool failed: {error}"
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })
        messages.append({"role": "user", "content": results})

    for block in response.content:
        if block.type == "text":
            print("Claude:", block.text)

    if response.stop_reason != "end_turn":
        print("Stopped early:", response.stop_reason, "- start again with a smaller request.")
        break