# Better RAG (Lecture 12)

**In one line:** first find out what failed, the search or the answer. Then fix only that part.

- **Search failure:** the right chunk never reached the prompt. Fix the chunks or the search.
- **Answer failure:** the right chunk was there, but the AI used it badly. Fix the prompt.

A better prompt can't fix a missing chunk. So always **print the chunks before changing anything**.

**The full path:** question -> filter -> search by meaning + search by words -> join (RRF) -> rerank -> best 3 -> prompt -> answer

## The 7 fixes

**1. Better chunks**
- Cut at headings and paragraphs first. Cut by length only if a part is still too long.
- Keep the title in every chunk. "Within 24 hours" alone doesn't say 24 hours for what.
- Small chunk = exact, but can lose a condition. Big chunk = more context, but mixes topics.
- Overlap = repeat a little text in the next chunk, so a rule cut in half isn't lost.
- Start with 400 to 600 tokens and 10 to 20% overlap, then test. No size is right for everything.
- Semantic chunking = cut where the meaning changes. For long text with no headings.

```python
step = size - overlap
chunks = [words[i:i + size] for i in range(0, len(words), step)]
```

**2. Top K** = how many chunks to take

Too few misses an exception. Too many adds noise and costs more. Try 3, 5 and 8, and read the chunks.

**3. Threshold** = the lowest score I accept
```python
good = [m for m in result.matches if m.score >= 0.6]
if not good:
    return "I don't have that information."
```
A score of 0.9 does **not** mean 90% correct. Each model has its own scale, so test with real questions.

I tried it on my bike shop. The best chunk for a cricket question scored 0.42, and for 4 real questions it scored 0.73 or more. So 0.6 is a fair start there.

**4. Metadata filter** = search only some of the chunks
```python
index.query(vector=q, top_k=3, include_metadata=True, namespace="policies",
            filter={"source": {"$in": ["refunds.md", "cancellation.md"]}})
```
Don't filter too much. The answer may need a special rule **and** the general rule.

**5. Hybrid search** = meaning + exact words
- Meaning (vectors) knows that "money back" is "refund".
- Exact words (BM25) finds codes such as DMG-7 or VX-3.

```python
bm25 = BM25Okapi([chunk.lower().split() for chunk in chunks])   # uv add rank-bm25
scores = bm25.get_scores(question.lower().split())
```

**6. RRF** = join the two lists by place, not by score

The two scores use different scales, so I can't add them. Each list gives a chunk `1 / (60 + place)` points.
```python
def rrf(lists):
    points = {}
    for one_list in lists:
        for place, chunk_id in enumerate(one_list, start=1):
            points[chunk_id] = points.get(chunk_id, 0) + 1 / (60 + place)
    return sorted(points, key=points.get, reverse=True)
```
A chunk that is high in both lists wins.

**7. Reranking** = sort again, more carefully

Fetch 10 to 20 chunks fast, let a slower model read the question and each chunk **together**, then keep the best 3 to 5.
```python
reranker = TextCrossEncoder("Xenova/ms-marco-MiniLM-L-6-v2")    # comes with fastembed
scores = list(reranker.rerank(question, chunks))
```
It only changes the order. It can't find a chunk that the search missed.

## Which fix for which problem?

| What I see | Fix |
| --- | --- |
| A rule and its exception are in different chunks | Better chunks |
| The right chunk is just below my top K | Bigger top K, or reranking |
| A cricket question still brings bike policies | Threshold |
| Results from the wrong topic | Metadata filter |
| A product code is missed | Hybrid search |
| The right chunk is there, but the answer is wrong | Better prompt |

## Remember
- **Context engineering** = choosing what the AI sees, and in what order. Say which rule wins: "A special rule beats the general rule."
- Change one thing at a time, and ask the same test questions before and after.
- New chunks? Clear the old ones first, or use a new namespace. Otherwise old and new get mixed.
- Each fix adds work. A small shop with 12 chunks may not need them all.

## Practise without AI
1. Write the full path from memory, as comments.
2. Add the threshold to `answer_user_query` in lecture 11. Test it with a cricket question.
3. Write `rrf` from memory. Test it with two short lists on paper first.
4. Cover the right side of the table, and name each fix.
