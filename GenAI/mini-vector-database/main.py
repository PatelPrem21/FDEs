import time

import numpy as np

# STEP 1: make 100,000 fake vectors, each with 384 numbers (same size as your movie app)
rng = np.random.default_rng(42)
centres = rng.normal(size=(100, 384))         # 100 topics
topics = rng.integers(0, 100, size=100_000)   # give every vector a topic
vectors = (centres[topics] + rng.normal(size=(100_000, 384))).astype("float32")
vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)   # make every length 1


# STEP 2: brute force = compare the question with every vector
def brute_force(question, limit=5):
    scores = vectors @ question               # cosine similarity, because all lengths are 1
    return np.argsort(-scores)[:limit]


# STEP 3: search, and measure the time
question = vectors[0]
start = time.perf_counter()
result = brute_force(question)
ms = (time.perf_counter() - start) * 1000

print("Closest:", result)
print(f"Compared {len(vectors):,} vectors in {ms:.1f} ms")
