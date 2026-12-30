import os
import sys
from pathlib import Path

import anthropic
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import find_dotenv, load_dotenv
from fastembed import TextEmbedding
from pinecone import Pinecone, ServerlessSpec

load_dotenv(find_dotenv())

INDEX_NAME = "harbour-bikes"
NAMESPACE = "policies"
CHAT_MODEL = "claude-haiku-5-5"
claude = anthropic.Anthropic()                    # reads ANTHROPIC_API_KEY from .env
TOP_K = 3

# The free open-source embedding model from your movie app: text -> 384 numbers
embedder = TextEmbedding("BAAI/bge-small-en-v1.5", cache_dir="../netflix-movie-recommend/model_cache")

pinecone_client = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
if not pinecone_client.has_index(INDEX_NAME):     # create it only the first time
    pinecone_client.create_index(
        name=INDEX_NAME,
        dimension=384,                            # must match the embedding model
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1"),
    )
pinecone_index = pinecone_client.Index(INDEX_NAME)


# LOAD: read the policies, cut them into paragraphs, embed them, store them
def load_knowledge_base():
    ids, chunks, files = [], [], []
    for file in sorted(Path("policies").glob("*.md")):
        if file.name.startswith("staff-only"):
            continue                              # customers must never see this file
        title, *paragraphs = file.read_text().strip().split("\n")
        for number, paragraph in enumerate(paragraphs):
            ids.append(f"{file.name}-{number}")   # fixed id, so loading again makes no copies
            chunks.append(f"{title}\n{paragraph}")
            files.append(file.name)

    records = []
    for i, vector in enumerate(embedder.embed(chunks)):
        records.append({
            "id": ids[i],
            "values": vector.tolist(),
            "metadata": {"text": chunks[i], "source": files[i]},
        })
    pinecone_index.upsert(vectors=records, namespace=NAMESPACE)
    return len(records)


# ASK: embed the question, find the closest chunks, let Claude answer from them
def answer_user_query(question):
    question_vector = list(embedder.query_embed(question))[0].tolist()
    result = pinecone_index.query(
        vector=question_vector,
        top_k=TOP_K,
        include_metadata=True,
        namespace=NAMESPACE,
    )
    for match in result.matches:                  # show what the search found
        print(f"{match.score:.2f}  {match.metadata['source']}")

    context = "\n\n".join(match.metadata["text"] for match in result.matches)
    instructions = f"""You are a customer support assistant for Harbour Bikes, a bike rental shop.
                        Answer using ONLY the shop information below.
                        If the answer is not there, say: "I don't have that information."

                        SHOP INFORMATION
                        {context}"""

    response = claude.messages.create(
    model=CHAT_MODEL,
    max_tokens=1500,
    system=instructions,                      # the rules + the chunks we found
    messages=[{"role": "user", "content": question}],
    )
    answer = "".join(block.text for block in response.content if block.type == "text")
    files = list(dict.fromkeys(match.metadata["source"] for match in result.matches))
    return {"answer": answer, "files_found": files}


# API: POST /ask
app = FastAPI()


class Question(BaseModel):
    question: str


@app.post("/ask")
def ask(body: Question):
    return answer_user_query(body.question)


if __name__ == "__main__":
    if sys.argv[1:] == ["load"]:
        print(f"Stored {load_knowledge_base()} chunks in Pinecone")
    else:
        print(answer_user_query(input("Question: "))["answer"])