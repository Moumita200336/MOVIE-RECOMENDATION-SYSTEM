'''from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from difflib import get_close_matches


# ------------------------------------------
# BUILD MODEL
# ------------------------------------------
def build_content_model(movies):

    # convert tags into TF-IDF matrix
    tfidf = TfidfVectorizer(stop_words='english')
    matrix = tfidf.fit_transform(movies['tags'])

    # cosine similarity
    similarity = cosine_similarity(matrix, matrix)

    return similarity


# ------------------------------------------
# GET RECOMMENDATIONS
# ------------------------------------------
def get_content_recommendations(title, movies, similarity, top_n=10):

    # normalize movie titles
    titles = movies['title'].str.lower().tolist()
    title = title.lower().strip()

    # ------------------------------------------
    # FUZZY MATCH (fix wrong typing)
    # ------------------------------------------
    match = get_close_matches(title, titles, n=1, cutoff=0.5)

    if not match:
        return []

    title = match[0]

    # mapping title → index
    indices = {t.lower(): i for i, t in enumerate(movies['title'])}
    idx = indices[title]

    # input movie genres
    input_genres = set(movies.iloc[idx]['genres'])

    # similarity scores
    sim_scores = list(enumerate(similarity[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    # remove same movie
    sim_scores = sim_scores[1:top_n + 1]

    recommendations = []

    for i, score in sim_scores:

        movie_genres = set(movies.iloc[i]['genres'])

        # ------------------------------------------
        # GENRE MATCH %
        # ------------------------------------------
        if len(input_genres) > 0:
            genre_score = len(input_genres & movie_genres) / len(input_genres) * 100
        else:
            genre_score = 0

        recommendations.append({
            "title": movies.iloc[i]['title'],
            "match_percent": round(score * 100, 2),
            "genre_match": round(genre_score, 2),
            "rating": round(movies.iloc[i]['rating'], 1)
        })

    return recommendations'''

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from difflib import get_close_matches


# ------------------------------------------
# BUILD CONTENT MODEL
# ------------------------------------------
def build_content_model(movies):

    tfidf = TfidfVectorizer(stop_words='english')
    matrix = tfidf.fit_transform(movies['tags'])

    similarity = cosine_similarity(matrix, matrix)

    return similarity


# ------------------------------------------
# GET RECOMMENDATIONS
# ------------------------------------------
def get_content_recommendations(title, movies, similarity, top_n=10):

    # Normalize titles
    titles = movies['title'].str.lower().tolist()
    title = title.lower().strip()

    # Fuzzy match (handles "bat man" → "batman")
    match = get_close_matches(title, titles, n=1, cutoff=0.5)

    if not match:
        return []

    title = match[0]

    # Map title → index
    indices = {t.lower(): i for i, t in enumerate(movies['title'])}
    idx = indices[title]

    input_genres = set(movies.iloc[idx]['genres'])

    results = []
    seen = set()

    # ------------------------------------------
    # STEP 1: SERIES MOVIES FIRST (Batman etc.)
    # ------------------------------------------
    base_word = title.split()[0]

    series_movies = movies[
        movies['title'].str.lower().str.contains(base_word)
    ]

    for i, row in series_movies.iterrows():

        movie_name = row['title']

        if movie_name.lower() == title:
            continue

        movie_genres = set(row['genres'])

        # GENRE MATCH SCORE
        if len(input_genres) > 0:
            genre_score = len(input_genres & movie_genres) / len(input_genres)
        else:
            genre_score = 0

        # CONTENT SIMILARITY SCORE
        sim_score = similarity[idx][i]

        # FINAL MATCH %
        final_score = (0.7 * sim_score + 0.3 * genre_score) * 100

        results.append({
            "title": movie_name,
            "match_percent": round(final_score, 2),
            "rating": round(row['rating'], 1),
            "genres": " • ".join(row['genres'])
        })

        seen.add(movie_name)

    # ------------------------------------------
    # STEP 2: OTHER SIMILAR MOVIES
    # ------------------------------------------
    sim_scores = list(enumerate(similarity[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    for i, score in sim_scores:

        movie_name = movies.iloc[i]['title']

        if movie_name in seen or movie_name.lower() == title:
            continue

        movie_genres = set(movies.iloc[i]['genres'])

        if len(input_genres) > 0:
            genre_score = len(input_genres & movie_genres) / len(input_genres)
        else:
            genre_score = 0

        final_score = (0.7 * score + 0.3 * genre_score) * 100

        results.append({
            "title": movie_name,
            "match_percent": round(final_score, 2),
            "rating": round(movies.iloc[i]['rating'], 1),
            "genres": " • ".join(movies.iloc[i]['genres'])
        })

        if len(results) >= top_n:
            break

    # ------------------------------------------
    # SORT BY MATCH %
    # ------------------------------------------
    results = sorted(results, key=lambda x: x['match_percent'], reverse=True)

    return results[:top_n]