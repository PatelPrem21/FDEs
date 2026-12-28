import json
import re
from difflib import get_close_matches

import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastembed import TextEmbedding

app = FastAPI()

MAX_LETTERS = 200   # longest search we accept

# STEP 1: load the movies
with open("movies.json", encoding="utf-8") as f:
    movies = json.load(f)

# STEP 2: turn every description into an embedding (a list of 384 numbers)
# This happens once, when the server starts.
# cache_dir keeps the model in this folder, so it is not downloaded again.
model = TextEmbedding("BAAI/bge-small-en-v1.5", cache_dir="model_cache")   # open-source, runs on your Mac
descriptions = [movie["description"] for movie in movies]
movie_vectors = list(model.embed(descriptions))
print(f"{len(movies)} movies loaded, {len(movie_vectors[0])} numbers each")


# STEP 3: how close are two meanings? Higher = closer
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


# STEP 4: compare one vector with every movie, sort, keep the best ones (3 unless you ask for more)
def find_closest(vector, skip=None, limit=3):
    matches = []
    for movie, movie_vector in zip(movies, movie_vectors):
        if movie is skip:
            continue                 # a movie is always closest to itself, so leave it out
        score = cosine_similarity(vector, movie_vector)
        # float() because JSON can't hold a numpy number
        matches.append({**movie, "score": float(score)})   # the movie's details plus its score
    matches.sort(key=lambda match: match["score"], reverse=True)
    return matches[:limit]


# The movies closest to one of our own movies.
# We already have its vector, so the model has nothing to do.
def find_similar(movie, limit=3):
    return find_closest(movie_vectors[movies.index(movie)], skip=movie, limit=limit)


# STEP 5: did you type a movie's name? Embeddings only know the descriptions, so check the titles too
def simplify(text):
    # "Chak De! India" -> "chak de india", so capitals and symbols don't matter
    text = text.lower().replace("&", " and ")
    return " ".join(re.findall(r"[a-z0-9]+", text))


def find_by_title(request):
    request = simplify(request)
    titles = [simplify(movie["title"]) for movie in movies]

    # 1. The full name
    if request in titles:
        return [movies[titles.index(request)]]

    # 2. Whole words from the name: "munna bhai" finds both Munna Bhai movies
    if len(request) >= 4:
        found = [movie for movie, title in zip(movies, titles) if f" {request} " in f" {title} "]
        if found:
            return found

    # 3. A small spelling mistake: "bhag milka bhag". 0.8 means 80% the same letters
    close = get_close_matches(request, titles, n=1, cutoff=0.8)
    return [movies[titles.index(close[0])]] if close else []


# STEP 6: the addresses the browser can ask for
@app.get("/")
def page():
    return FileResponse("index.html")


@app.get("/movies")
def all_movies():
    return movies


# You typed a movie name: send back only that movie (you click it to see similar ones).
# You typed a mood: turn it into a vector, then send back the closest movies.
@app.get("/recommend")
def recommend(
    request: str,
    limit: int = Query(default=3, ge=1, le=10),   # how many movies for a mood, from 1 to 10
):
    # Stop early with a clear message if there is nothing useful to search for
    if not any(letter.isalnum() for letter in request):
        raise HTTPException(422, "Type a mood or a movie name first.")
    if len(request) > MAX_LETTERS:
        raise HTTPException(422, f"That search is too long. Use at most {MAX_LETTERS} letters.")

    found = find_by_title(request)
    if found:
        return {"type": "title", "movies": found}

    request_vector = list(model.embed([request]))[0]
    return {"type": "mood", "movies": find_closest(request_vector, limit=limit)}


# You clicked a movie: find others like it
@app.get("/similar")
def similar(title: str, limit: int = Query(default=3, ge=1, le=10)):
    for movie in movies:
        if movie["title"] == title:
            return find_similar(movie, limit)
    raise HTTPException(404, "Movie not found")


# The poster pictures (made by get_posters.py)
app.mount("/posters", StaticFiles(directory="posters", check_dir=False))
