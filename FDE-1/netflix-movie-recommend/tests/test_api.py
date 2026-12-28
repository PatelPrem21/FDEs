# Checks the addresses the browser uses. TestClient calls the app without starting a server.
from fastapi.testclient import TestClient

from main import app, movies

client = TestClient(app)


def titles(movie_list):
    return [movie["title"] for movie in movie_list]


def test_the_page_opens():
    response = client.get("/")
    assert response.status_code == 200
    assert "Movie Mood" in response.text


def test_movies_sends_every_movie():
    assert client.get("/movies").json() == movies


def test_searching_a_name_sends_only_that_movie():
    answer = client.get("/recommend", params={"request": "dangal"}).json()
    assert answer["type"] == "title"
    assert titles(answer["movies"]) == ["Dangal"]


def test_searching_a_mood_sends_3_movies():
    answer = client.get("/recommend", params={"request": "lost in space"}).json()
    assert answer["type"] == "mood"
    assert set(titles(answer["movies"])) == {"Gravity", "Interstellar", "The Martian"}


def test_similar_sends_3_other_movies():
    similar = client.get("/similar", params={"title": "Dangal"}).json()
    assert len(similar) == 3
    assert "Dangal" not in titles(similar)


def test_similar_with_an_unknown_movie_is_not_found():
    assert client.get("/similar", params={"title": "No such movie"}).status_code == 404


def test_limit_changes_how_many_movies_you_get():
    mood = client.get("/recommend", params={"request": "lost in space", "limit": 5}).json()
    similar = client.get("/similar", params={"title": "Dangal", "limit": 1}).json()
    assert len(mood["movies"]) == 5
    assert len(similar) == 1


def test_limit_must_be_from_1_to_10():
    for limit in (0, 11):
        response = client.get("/recommend", params={"request": "lost in space", "limit": limit})
        assert response.status_code == 422


def test_an_empty_search_gets_a_clear_message():
    for request in ("", "   ", "!!!"):
        response = client.get("/recommend", params={"request": request})
        assert response.status_code == 422
        assert response.json()["detail"] == "Type a mood or a movie name first."


def test_a_very_long_search_gets_a_clear_message():
    assert client.get("/recommend", params={"request": "a" * 200}).status_code == 200
    response = client.get("/recommend", params={"request": "a" * 201})
    assert response.status_code == 422
    assert "too long" in response.json()["detail"]
