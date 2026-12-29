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

# STEP 4: build the index: pick 100 centre points, then put every vector in its closest group
centroids = vectors[rng.choice(len(vectors), 100, replace=False)]
closest_group = np.argmax(vectors @ centroids.T, axis=1)
groups = [np.where(closest_group == g)[0] for g in range(100)]


# STEP 5: IVF search = look only inside the closest groups
def ivf_search(question, probes=5, limit=5):
    best_groups = np.argsort(-(centroids @ question))[:probes]
    ids = np.concatenate([groups[g] for g in best_groups])
    scores = vectors[ids] @ question
    return ids[np.argsort(-scores)[:limit]], len(ids)


start = time.perf_counter()
result, checked = ivf_search(question)
ms = (time.perf_counter() - start) * 1000

print("IVF closest:", result)
print(f"Compared {checked:,} vectors in {ms:.1f} ms")

# STEP 6: recall = how many of the real top 5 did IVF find? Try 50 questions
test_questions = vectors[rng.choice(len(vectors), 50, replace=False)]

print("\nprobes | compared | recall")
for probes in [1, 5, 20, 30, 40, 50, 70, 100]:
    found = 0
    total_checked = 0
    for q in test_questions:
        correct = brute_force(q)
        result, checked = ivf_search(q, probes=probes)
        found += len(set(correct) & set(result))
        total_checked += checked
    print(f"{probes:>6} | {total_checked // 50:>8,} | {found / (50 * 5):.0%}")