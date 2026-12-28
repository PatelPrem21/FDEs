# Movie Mood

A Netflix-style web page that recommends movies by meaning. Type a mood such as "lost in space", or search for a movie by name and click it to see similar ones.

It uses [BAAI/bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5), a small open-source embedding model that runs on your own computer. There is no API key and nothing to pay.

- 111 movies, mostly Bollywood.
- **Search a mood:** shows the 3 movies that fit best.
- **Search a name:** shows only that movie. Part of a name and small spelling mistakes work too.
- **Click a movie:** shows its details and the 3 movies most like it.
- **Browse:** filter the full list by Bollywood or Hollywood.
- **Share:** every search and movie has its own link, such as `/?movie=Dangal`, so the Back button works too.

## Run it

You need [uv](https://docs.astral.sh/uv/).

1. In this folder, download the posters: `uv run get_posters.py`. This takes a few minutes, because Wikipedia limits how quickly you can ask.
2. Start the app: `uv run fastapi dev main.py`. The first start also downloads the model (64 MB) into `model_cache`.
3. Open http://127.0.0.1:8000

You can skip step 1. Movies without a poster show a coloured tile with the title.

## How it works

1. When the server starts, the model turns every movie description into an embedding: a list of 384 numbers that holds its meaning.
2. When you search, the server checks the movie names first. If one matches, it sends back that movie.
3. If no name matches, it treats your words as a mood. It turns them into an embedding too, compares it with every movie using cosine similarity, and sends back the 3 closest.
4. When you click a movie, it does the same comparison with that movie's saved embedding.

| Address | What it gives |
| --- | --- |
| `/` | The web page |
| `/movies` | Every movie |
| `/recommend?request=lost in space` | A movie found by name, or the 3 best for a mood |
| `/similar?title=Dangal` | The 3 movies most like this one |

Add `&limit=5` to the last two to get a different number of recommendations, from 1 to 10.

## Add a movie

1. Copy an entry in `movies.json` and change its details. `wikipedia` is the exact title of the film's Wikipedia page.
2. Run `uv run get_posters.py` again. It skips the posters you already have.
3. Restart the server.

## Run the tests

`uv run pytest`

The tests are in the `tests` folder. They need the model, so start the app once first.

## Limits

- It only knows the short descriptions in `movies.json`, so a vague mood can miss.
- A single word from a movie's name counts as a name, so "dark" finds The Dark Knight. Use a few words for a mood, such as "dark movie".
- The posters are copyrighted, so they are not in this repo.
