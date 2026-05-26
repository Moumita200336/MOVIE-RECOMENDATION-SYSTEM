import pandas as pd
import ast

def load_data():
    movies = pd.read_csv("data/tmdb_5000_movies.csv")
    credits = pd.read_csv("data/tmdb_5000_credits.csv")

    credits.columns = ['movie_id','title','cast','crew']
    movies = movies.merge(credits, on='title')

    return movies


def preprocess(movies):

    def convert(text):
        return [i['name'] for i in ast.literal_eval(text)]

    movies['genres'] = movies['genres'].apply(convert)
    movies['overview'] = movies['overview'].fillna('')

    movies['tags'] = movies['overview'] + " " + movies['genres'].apply(lambda x: " ".join(x))
    movies['rating'] = movies['vote_average']

    return movies