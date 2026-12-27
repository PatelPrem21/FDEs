# Website builder

An AI agent that builds websites. You describe a website in the terminal, and Claude writes the HTML, CSS and JavaScript files. It uses the same agent loop as [lecture 6](../lec-6), with new tools.

| Tool | What it does |
| --- | --- |
| `write_file` | Creates a file, or replaces it |
| `read_file` | Reads a file, so Claude can change a website it made before |
| `list_files` | Lists the files made so far |

## Run it

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Create one file named `.env` in the main `FDEs` folder, with this line: `ANTHROPIC_API_KEY=your-key-here`. Every project uses this same file.
2. In this folder, run: `uv run main.py`
3. Type a session id, such as `prem`. Use the same one next time to find your websites again.
4. Ask for a website, such as "Build a one-page site for a coffee shop".
5. Open the site's `index.html` from `generated-sites/<session id>/<site name>/` in your browser.

You can then ask for changes. Type `quit` to stop.

## How it works

1. Claude gets your request and a description of each tool.
2. It asks for a tool, for example `write_file` with a path and the file's content. Claude never touches the disk itself.
3. My Python code runs the tool and sends the result back.
4. This repeats until the website is finished, up to 20 calls to Claude per request.

## Keeping each user's files separate

Each session id has its own folder. Before every read or write, `safe_path` works out the full path and refuses anything outside that folder, such as `../someone-else/index.html`. The code decides which files Claude can touch, not the prompt.

## Limits

- A session id is not a password. Anyone who types the same id sees the same websites.
- The websites are saved, but the chat is not. After a restart, Claude can still read the files.
- `generated-sites` is ignored by Git, so test websites stay on your computer.
