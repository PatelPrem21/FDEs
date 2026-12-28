# FDEs

This repo holds my Forward Deployed Engineer learning and projects. I am following the [Coder Army FDE course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course) and building it in Python with FastAPI and Claude.

## FDE-1

| Folder | What it covers |
| --- | --- |
| [lec-1](FDE-1/lec-1) | What an FDE does, and AI basics (notes) |
| [lec-2](FDE-1/lec-2) | How large language models work (notes) |
| [lec-3](FDE-1/lec-3) | Calling Claude from Postman, then from a FastAPI app |
| [lec-4](FDE-1/lec-4) | A customer support chatbot with memory |
| [lec-5](FDE-1/lec-5) | Streaming replies |
| [lec-6](FDE-1/lec-6) | An AI agent with tools: calculator, live weather and currency |
| [prems-assistant](FDE-1/prems-assistant) | A chat web page that brings lectures 3 to 6 together |
| [website_builder](FDE-1/website_builder) | An AI agent that writes websites from a description, in the terminal |
| [netflix-movie-recommend](FDE-1/netflix-movie-recommend) | A movie recommender web page that uses embeddings from a local open-source model |

## Run a project

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Create one file named `.env` in this main folder, with this line: `ANTHROPIC_API_KEY=your-key-here`. Every project uses this same file, and Git ignores it.
2. Go to a project folder, for example: `cd FDE-1/prems-assistant`
3. Start the app: `uv run fastapi dev main.py`
4. Open http://127.0.0.1:8000

The movie recommender needs no API key, so skip step 1 for that one.

Lectures 3 and 4 have no web page, so use http://127.0.0.1:8000/docs or Postman for those.
