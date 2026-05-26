import requests
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import TMDB_API_KEY

def fetch_poster(movie_name):

    url = f"https://api.themoviedb.org/3/search/movie?api_key={TMDB_API_KEY}&query={movie_name}"

    try:
        data = requests.get(url).json()

        if 'results' in data and len(data['results']) > 0:
            poster_path = data['results'][0].get('poster_path')

            if poster_path:
                return "https://image.tmdb.org/t/p/w500" + poster_path

    except:
        pass

    return "https://via.placeholder.com/300x450?text=No+Image"