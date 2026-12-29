# Mini vector database

A small vector database built from scratch with NumPy, to learn how search by meaning works on a lot of data. It makes 100,000 random vectors in 100 topics, then finds the 5 closest to a question in two ways:

- **Brute force:** compares the question with every vector. Always right, but slower.
- **IVF (inverted file index):** puts the vectors into 100 groups first, then looks only in the groups closest to the question. Faster, but it can miss some answers.

Each vector has 384 numbers, the same size as in the [movie recommender](../netflix-movie-recommend).

## Run it

You need [uv](https://docs.astral.sh/uv/). In this folder, run:

```bash
uv run main.py
```

There is no API key and nothing to pay.

## Results

Time for one search, on my Mac. It changes a little on each run.

| Search | Vectors compared | Time |
| --- | --- | --- |
| Brute force | 100,000 | 9.6 ms |
| IVF with 5 probes | 5,881 | 2.2 ms |

**Probes** is how many groups IVF looks in. **Recall** is how many of the real top 5 it finds, averaged over 50 questions.

| Probes | Vectors compared | Recall |
| --- | --- | --- |
| 1 | 1,228 | 60% |
| 5 | 5,076 | 74% |
| 20 | 20,618 | 91% |
| 30 | 30,534 | 95% |
| 40 | 40,504 | 97% |
| 50 | 50,148 | 98% |
| 70 | 70,309 | 99% |
| 100 | 100,000 | 100% |

The questions are vectors from the database itself, so each one always finds itself. With completely new questions, recall could be lower.

## What I found

- **More probes means better answers but more work.** With 1 or 5 probes, too many answers are missed. With 100, IVF checks everything, so it saves nothing.
- **About 30 probes is a good choice here.** It reaches 95% recall and compares less than a third of the vectors. After that, each extra group helps less.
- **Choose the recall first.** Decide what the project needs, such as 95%, then use the smallest number of probes that reaches it.
- **Small data doesn't need IVF.** Checking all 100,000 vectors takes only about 10 ms and is always right.
- **IVF saves comparisons, not memory.** I tried 10 million vectors and my Mac ran out of memory, even with only IVF. The vectors alone need about 15 GB (10 million × 384 numbers × 4 bytes).
