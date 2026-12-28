# Downloads one small poster for each movie from Wikipedia into the posters folder.
# Run it again after adding movies: it skips the posters you already have.
#     uv run get_posters.py
import json
import time
from pathlib import Path

import httpx

SECONDS_BETWEEN = 2      # Wikipedia blocks us for a while if we ask too quickly

with open("movies.json", encoding="utf-8") as f:
    movies = json.load(f)

Path("posters").mkdir(exist_ok=True)
missing = [movie for movie in movies if not Path(movie["poster"]).exists()]
browser = httpx.Client(headers={"User-Agent": "movie-poster-script/1.0"}, timeout=60, follow_redirects=True)


def get(address, params=None):
    # If Wikipedia says "too many requests" (429), wait as long as it asks, then try again
    for attempt in range(4):
        response = browser.get(address, params=params)
        if response.status_code != 429:
            break
        wait = response.headers.get("retry-after", "")
        time.sleep(int(wait) if wait.isdigit() else 30)
    return response.raise_for_status()


def find_pages(group):
    # Ask about up to 50 films in one go: the main picture and the short description
    answer = get("https://en.wikipedia.org/w/api.php", {
        "action": "query",
        "format": "json",
        "formatversion": 2,
        "redirects": 1,
        "titles": "|".join(movie["wikipedia"] for movie in group),
        "prop": "pageimages|description",
        "piprop": "thumbnail",
        "pilimit": 50,
        "pithumbsize": 330,      # width in pixels, small so it loads quickly
        "pilicense": "any",
    }).json()["query"]
    pages = {page["title"]: page for page in answer["pages"]}
    # Wikipedia sometimes renames or redirects a title, so follow those changes
    for change in answer.get("normalized", []) + answer.get("redirects", []):
        for movie in group:
            if movie["wikipedia"] == change["from"]:
                movie["wikipedia"] = change["to"]
    return pages


for start in range(0, len(missing), 50):
    group = missing[start:start + 50]
    pages = find_pages(group)
    for movie in group:
        page = pages.get(movie["wikipedia"], {})

        # The description looks like "1975 Indian film by Ramesh Sippy".
        # If the year or the word "film" is missing, it may be the wrong page.
        about = f"{page.get('title', '')}, {page.get('description', '')}"
        if str(movie["year"]) not in about or "film" not in about:
            print(f"CHECK   {movie['title']}: Wikipedia says '{about}'", flush=True)
            continue
        if "thumbnail" not in page:
            print(f"NONE    {movie['title']}: no picture", flush=True)
            continue

        try:
            picture = get(page["thumbnail"]["source"])
            Path(movie["poster"]).write_bytes(picture.content)
            print(f"SAVED   {movie['title']}: {about}", flush=True)
        except httpx.HTTPError as error:
            print(f"FAILED  {movie['title']}: {type(error).__name__}", flush=True)
        time.sleep(SECONDS_BETWEEN)
