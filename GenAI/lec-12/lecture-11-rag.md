# RAG (Lecture 11)

**RAG = Retrieve, Augment, Generate:** find the right text, add it to the prompt, then let the AI answer from it.

**Why:** the AI doesn't know our documents. RAG doesn't train the model. If a policy changes, we just load it again.

- **LOAD (once):** read files -> cut into chunks -> embed -> store in Pinecone
- **ASK (every question):** embed the question -> find top 3 -> put them in the prompt -> Claude answers

## The 7 code blocks

**1. Set up**
```python
load_dotenv(find_dotenv())
embedder = TextEmbedding("BAAI/bge-small-en-v1.5")
pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
index = pc.Index("harbour-bikes")
claude = anthropic.Anthropic()
```

**2. Read and chunk** (chunk = title + one paragraph; also save an id and the file name)
```python
for file in Path("policies").glob("*.md"):
    title, *paragraphs = file.read_text().strip().split("\n")
```

**3. Embed and store**
```python
vectors = embedder.embed(chunks)
record = {"id": ..., "values": vector.tolist(), "metadata": {"text": ..., "source": ...}}
index.upsert(vectors=records, namespace="policies")
```

**4. Search**
```python
q = list(embedder.query_embed(question))[0].tolist()
result = index.query(vector=q, top_k=3, include_metadata=True, namespace="policies")
```

**5. Build the prompt**
```python
context = "\n\n".join(m.metadata["text"] for m in result.matches)
```
Rule: "Answer using ONLY the information below. If it's not there, say: I don't have that information."

**6. Generate**
```python
response = claude.messages.create(
    model="claude-haiku-5-5", max_tokens=1500,
    system=instructions,
    messages=[{"role": "user", "content": question}],
)
answer = response.content[0].text
```

**7. API**
```python
class Question(BaseModel):
    question: str

@app.post("/ask")
def ask(body: Question):
    return answer_user_query(body.question)
```

## Remember
- Same model for storing and for searching
- Index dimension = the model's numbers (bge-small = 384)
- Metadata holds the text, because we can't turn a vector back into text
- Fixed id + upsert = no copies when loading again
- Search always returns something, even for cricket. The rule makes the AI say "I don't know".
- Secret files: don't load them. Never depend on the prompt to hide them.

## My mistakes
- 1024 index + 384 model = doesn't fit
- An index with a built-in model can't store my own vectors

## Practise without AI
1. Write only the LOAD and ASK steps from memory, as comments.
2. Fill in the code under each comment. Library docs are fine.
3. Stuck for 10 minutes? Look at the diary, not at AI.
4. Do it again the next day, and once more 3 days later.
