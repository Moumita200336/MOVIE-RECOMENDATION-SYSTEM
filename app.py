from flask import Flask, render_template, request

from utils.data_loader import load_data, preprocess
from models.content_model import build_content_model, get_content_recommendations
from utils.helper import fetch_poster

app = Flask(__name__)

movies = preprocess(load_data())
similarity = build_content_model(movies)


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/recommend', methods=['POST'])
def recommend():

    movie = request.form['movie']

    recs = get_content_recommendations(movie, movies, similarity)

    for r in recs:
        r['poster'] = fetch_poster(r['title'])

    return render_template("result.html", results=recs)


if __name__ == "__main__":
    app.run(debug=True)