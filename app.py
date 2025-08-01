from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

# Sample movie database
MOVIES = [
    {
        'id': 1,
        'title': 'The Shawshank Redemption',
        'genre': 'Drama',
        'year': 1994,
        'rating': 9.3,
        'description': 'Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.',
        'poster': 'https://via.placeholder.com/300x450/4a90e2/ffffff?text=Shawshank'
    },
    {
        'id': 2,
        'title': 'The Godfather',
        'genre': 'Crime',
        'year': 1972,
        'rating': 9.2,
        'description': 'The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant son.',
        'poster': 'https://via.placeholder.com/300x450/8b4513/ffffff?text=Godfather'
    },
    {
        'id': 3,
        'title': 'The Dark Knight',
        'genre': 'Action',
        'year': 2008,
        'rating': 9.0,
        'description': 'When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests.',
        'poster': 'https://via.placeholder.com/300x450/2c3e50/ffffff?text=Dark+Knight'
    },
    {
        'id': 4,
        'title': 'Pulp Fiction',
        'genre': 'Crime',
        'year': 1994,
        'rating': 8.9,
        'description': 'The lives of two mob hitmen, a boxer, a gangster and his wife intertwine in four tales of violence and redemption.',
        'poster': 'https://via.placeholder.com/300x450/e74c3c/ffffff?text=Pulp+Fiction'
    },
    {
        'id': 5,
        'title': 'Forrest Gump',
        'genre': 'Drama',
        'year': 1994,
        'rating': 8.8,
        'description': 'The presidencies of Kennedy and Johnson, Vietnam, Watergate, and other history unfold through the perspective of an Alabama man.',
        'poster': 'https://via.placeholder.com/300x450/27ae60/ffffff?text=Forrest+Gump'
    },
    {
        'id': 6,
        'title': 'Inception',
        'genre': 'Sci-Fi',
        'year': 2010,
        'rating': 8.8,
        'description': 'A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea.',
        'poster': 'https://via.placeholder.com/300x450/9b59b6/ffffff?text=Inception'
    },
    {
        'id': 7,
        'title': 'The Matrix',
        'genre': 'Sci-Fi',
        'year': 1999,
        'rating': 8.7,
        'description': 'A computer hacker learns from mysterious rebels about the true nature of his reality and his role in the war against its controllers.',
        'poster': 'https://via.placeholder.com/300x450/16a085/ffffff?text=Matrix'
    },
    {
        'id': 8,
        'title': 'Goodfellas',
        'genre': 'Crime',
        'year': 1990,
        'rating': 8.7,
        'description': 'The story of Henry Hill and his life in the mob, covering his relationship with his wife Karen Hill and his mob partners.',
        'poster': 'https://via.placeholder.com/300x450/f39c12/ffffff?text=Goodfellas'
    },
    {
        'id': 9,
        'title': 'Titanic',
        'genre': 'Romance',
        'year': 1997,
        'rating': 7.8,
        'description': 'A seventeen-year-old aristocrat falls in love with a kind but poor artist aboard the luxurious, ill-fated R.M.S. Titanic.',
        'poster': 'https://via.placeholder.com/300x450/3498db/ffffff?text=Titanic'
    },
    {
        'id': 10,
        'title': 'Avatar',
        'genre': 'Sci-Fi',
        'year': 2009,
        'rating': 7.8,
        'description': 'A paraplegic Marine dispatched to the moon Pandora on a unique mission becomes torn between following his orders and protecting the world.',
        'poster': 'https://via.placeholder.com/300x450/1abc9c/ffffff?text=Avatar'
    },
    {
        'id': 11,
        'title': 'The Avengers',
        'genre': 'Action',
        'year': 2012,
        'rating': 8.0,
        'description': 'Earth\'s mightiest heroes must come together and learn to fight as a team to stop the mischievous Loki and his alien army.',
        'poster': 'https://via.placeholder.com/300x450/e67e22/ffffff?text=Avengers'
    },
    {
        'id': 12,
        'title': 'Casablanca',
        'genre': 'Romance',
        'year': 1942,
        'rating': 8.5,
        'description': 'A cynical American expatriate struggles to decide whether or not he should help his former lover and her fugitive husband escape.',
        'poster': 'https://via.placeholder.com/300x450/34495e/ffffff?text=Casablanca'
    }
]

def get_genres():
    """Get unique genres from the movie database"""
    return sorted(list(set(movie['genre'] for movie in MOVIES)))

def filter_movies(genre=None, min_rating=None, year_from=None, year_to=None):
    """Filter movies based on criteria"""
    filtered = MOVIES.copy()
    
    if genre and genre != 'All':
        filtered = [movie for movie in filtered if movie['genre'] == genre]
    
    if min_rating:
        filtered = [movie for movie in filtered if movie['rating'] >= float(min_rating)]
    
    if year_from:
        filtered = [movie for movie in filtered if movie['year'] >= int(year_from)]
    
    if year_to:
        filtered = [movie for movie in filtered if movie['year'] <= int(year_to)]
    
    return filtered

@app.route('/')
def home():
    # Get random featured movies for the homepage
    featured_movies = random.sample(MOVIES, min(6, len(MOVIES)))
    genres = get_genres()
    return render_template('index.html', 
                         title='MovieFinder - Discover Your Next Favorite Film',
                         featured_movies=featured_movies,
                         genres=genres)

@app.route('/recommendations', methods=['GET', 'POST'])
def recommendations():
    if request.method == 'POST':
        # Get form data
        genre = request.form.get('genre')
        min_rating = request.form.get('min_rating')
        year_from = request.form.get('year_from')
        year_to = request.form.get('year_to')
        
        # Filter movies based on criteria
        recommended_movies = filter_movies(genre, min_rating, year_from, year_to)
        
        # Shuffle for variety
        random.shuffle(recommended_movies)
        
        return render_template('recommendations.html',
                             title='Movie Recommendations',
                             movies=recommended_movies,
                             genres=get_genres(),
                             selected_genre=genre,
                             selected_rating=min_rating,
                             selected_year_from=year_from,
                             selected_year_to=year_to)
    
    # GET request - show form with random recommendations
    random_movies = random.sample(MOVIES, min(8, len(MOVIES)))
    return render_template('recommendations.html',
                         title='Movie Recommendations',
                         movies=random_movies,
                         genres=get_genres())

@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    movie = next((m for m in MOVIES if m['id'] == movie_id), None)
    if not movie:
        return render_template('404.html'), 404
    
    # Get similar movies (same genre, excluding current movie)
    similar_movies = [m for m in MOVIES if m['genre'] == movie['genre'] and m['id'] != movie_id]
    similar_movies = random.sample(similar_movies, min(3, len(similar_movies)))
    
    return render_template('movie_detail.html',
                         title=f"{movie['title']} - MovieFinder",
                         movie=movie,
                         similar_movies=similar_movies)

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    if query:
        # Search in title and description
        results = [movie for movie in MOVIES 
                  if query in movie['title'].lower() or query in movie['description'].lower()]
    else:
        results = []
    
    return render_template('search.html',
                         title='Search Results - MovieFinder',
                         movies=results,
                         query=query)

@app.route('/api/random')
def api_random():
    """API endpoint for random movie recommendation"""
    movie = random.choice(MOVIES)
    return jsonify(movie)

@app.route('/about')
def about():
    return render_template('about.html', title='About MovieFinder')

if __name__ == '__main__':
    app.run(debug=True)
