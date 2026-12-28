# Checks the maths behind the recommendations.
import numpy as np
import pytest

from main import cosine_similarity, find_closest, find_similar, movie_vectors, movies


# Tiny vectors with 2 numbers, so you can check the answers by hand
def test_same_direction_is_1():
    assert cosine_similarity(np.array([1, 2]), np.array([2, 4])) == pytest.approx(1)


def test_nothing_in_common_is_0():
    assert cosine_similarity(np.array([1, 0]), np.array([0, 1])) == pytest.approx(0)


def test_opposite_direction_is_minus_1():
    assert cosine_similarity(np.array([1, 0]), np.array([-1, 0])) == pytest.approx(-1)


def test_a_movie_is_closest_to_itself():
    best = find_closest(movie_vectors[0])[0]
    assert best["title"] == movies[0]["title"]
    assert best["score"] == pytest.approx(1)


def test_results_go_from_most_to_least_similar():
    scores = [match["score"] for match in find_closest(movie_vectors[0], limit=10)]
    assert scores == sorted(scores, reverse=True)


def test_similar_movies_leave_out_the_movie_itself():
    for movie in movies:
        similar = [match["title"] for match in find_similar(movie)]
        assert len(similar) == 3
        assert movie["title"] not in similar


def test_a_sequel_is_the_most_similar():
    drishyam = next(movie for movie in movies if movie["title"] == "Drishyam")
    assert find_similar(drishyam)[0]["title"] == "Drishyam 2"
