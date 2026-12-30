# Lecture 11: RAG

A support assistant for Harbour Bikes, a bike rental shop I invented. It answers questions from the shop's own policy files, and says which files the search found.

**RAG** means retrieval-augmented generation: find the right text, add it to the prompt, then let Claude answer from it.

## Files

- `main.py`: loads the policies, answers in the terminal, and has an API
- `policies/`: ten short policy files. All of them are invented.

## Run it

You need [uv](https://docs.astral.sh/uv/), an Anthropic API key and a [Pinecone](https://www.pinecone.io) API key.

1. In the `.env` file in the main `FDEs` folder, add both keys:

   ```
   ANTHROPIC_API_KEY=your-key-here
   PINECONE_API_KEY=your-key-here
   ```

2. In this folder, load the policies into Pinecone. Do this once, and again when a policy changes:

   ```bash
   uv run main.py load
   ```

3. Ask a question in the terminal:

   ```bash
   uv run main.py
   ```

4. Or start the API, and open http://127.0.0.1:8000/docs:

   ```bash
   uv run uvicorn main:app --reload
   ```

   Send a `POST` to `/ask` with this JSON body:

   ```json
   {"question": "Can I use the VX-3 charger on the Volt?"}
   ```

The first run creates the Pinecone index. It also downloads the free embedding model (about 64 MB) into `../netflix-movie-recommend/model_cache`, unless the [movie recommender](../netflix-movie-recommend) already did. Git ignores that folder.

## How it works

**Load, once:** read each file, cut it into paragraphs, keep the title with each one, turn them into vectors, and store them in Pinecone with the file name.

**Ask, every time:** turn the question into a vector, find the 3 closest chunks, put them in the prompt, and let Claude Haiku answer.

The terminal also prints the score of each chunk:

```
Question: Can I use the VX-3 charger on the Volt?
0.73  electric-bikes.md
0.50  deposits.md
0.49  cancellation.md
No, you should never use the VX-3 charger on the Volt. ...
```

## What I learned

- **RAG is not training.** The model doesn't change. If a policy changes, I load it again.
- **Use the same model for storing and searching,** and give the index the same size. My first index had 1,024 numbers but bge-small makes 384, so it didn't fit.
- **An index with a built-in model can't store my own vectors.** I needed a plain one.
- **Fixed ids stop copies.** Loading again replaces the old chunks.
- **Search always returns something,** even for a cricket question. The rule in the prompt makes Claude say "I don't have that information."
- **Don't load secret files.** The code skips `staff-only-discounts.md`, so no question can bring it out. A rule in the prompt is not enough.

Notes: [lectures 11 and 12](../lec-12)

Course: [Coder Army, Forward Deployed Engineer Full Course](https://github.com/adityatandon15/Forward-Deployed-Engineer-Full-Course)
