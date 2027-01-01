# FDEs

This repo holds my Forward Deployed Engineer learning and projects. I am following the [Coder Army FDE course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course) and building it in Python with FastAPI and Claude.

## GenAI

| Folder | What it covers |
| --- | --- |
| [lec-1](GenAI/lec-1) | What an FDE does, and AI basics (notes) |
| [lec-2](GenAI/lec-2) | How large language models work (notes) |
| [lec-3](GenAI/lec-3) | Calling Claude from Postman, then from a FastAPI app |
| [lec-4](GenAI/lec-4) | A customer support chatbot with memory |
| [lec-5](GenAI/lec-5) | Streaming replies |
| [lec-6](GenAI/lec-6) | An AI agent with tools: calculator, live weather and currency |
| [prems-assistant](GenAI/prems-assistant) | A chat web page that brings lectures 3 to 6 together |
| [website_builder](GenAI/website_builder) | An AI agent that writes websites from a description, in the terminal |
| [netflix-movie-recommend](GenAI/netflix-movie-recommend) | A movie recommender web page that uses embeddings from a local open-source model |
| [mini-vector-database](GenAI/mini-vector-database) | A small vector database from scratch: brute force, IVF search and recall |
| [lec-11](GenAI/lec-11) | RAG: a bike shop assistant that answers from its own policy files |
| [lec-12](GenAI/lec-12) | RAG and better RAG (notes for lectures 11 and 12) |
| [lec-13](GenAI/lec-13) | Structured output: Claude fills in a complaint form |
| [lec-14-15](GenAI/lec-14-15) | MCP: a task manager server, and a chat where Claude uses its tools |
| [lec-16](GenAI/lec-16) | A web page to ask Claude about an image, audio or video file |
| [mcp](GenAI/mcp) | MCP: one standard way to give tools to AI apps (planned) |

## NewTech

The technologies I am learning next, such as SQL, Docker, LangGraph and AWS, with one numbered folder for each. See [the full list](NewTech).

## Run a project

You need [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

1. Create one file named `.env` in this main folder, with this line: `ANTHROPIC_API_KEY=your-key-here`. Every project uses this same file, and Git ignores it. Lecture 11 also needs `PINECONE_API_KEY=your-key-here`.
2. Go to a project folder, for example: `cd GenAI/prems-assistant`
3. Start the app: `uv run fastapi dev main.py`
4. Open http://127.0.0.1:8000

The movie recommender and the mini vector database need no API key, so skip step 1 for those. The mini vector database has no web page: start it with `uv run main.py`.

Lectures 3 and 4 have no web page, so use http://127.0.0.1:8000/docs or Postman for those. Lecture 11 has its own steps in [its README](GenAI/lec-11).
