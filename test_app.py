import unittest
import json
from app import app, MOVIES, get_genres, filter_movies

class MovieFinderTestCase(unittest.TestCase):
    def setUp(self):
        """Set up test client"""
        self.app = app.test_client()
        self.app.testing = True

    def test_home_page(self):
        """Test the home page loads correctly"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'MovieFinder', response.data)
        self.assertIn(b'Discover Your Next Favorite Film', response.data)

    def test_recommendations_get(self):
        """Test recommendations page loads with GET request"""
        response = self.app.get('/recommendations')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Movie Recommendations', response.data)

    def test_recommendations_post(self):
        """Test recommendations page with POST request and filters"""
        response = self.app.post('/recommendations', data={
            'genre': 'Action',
            'min_rating': '8.0',
            'year_from': '2000',
            'year_to': '2020'
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Movie Recommendations', response.data)

    def test_movie_detail_valid(self):
        """Test movie detail page with valid movie ID"""
        response = self.app.get('/movie/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'The Shawshank Redemption', response.data)

    def test_movie_detail_invalid(self):
        """Test movie detail page with invalid movie ID"""
        response = self.app.get('/movie/999')
        self.assertEqual(response.status_code, 404)

    def test_search_with_query(self):
        """Test search functionality with a query"""
        response = self.app.get('/search?q=godfather')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Search Results', response.data)

    def test_search_empty_query(self):
        """Test search functionality with empty query"""
        response = self.app.get('/search?q=')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Search Results', response.data)

    def test_api_random(self):
        """Test random movie API endpoint"""
        response = self.app.get('/api/random')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('id', data)
        self.assertIn('title', data)
        self.assertIn('genre', data)

    def test_about_page(self):
        """Test about page loads correctly"""
        response = self.app.get('/about')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'About MovieFinder', response.data)

    def test_get_genres_function(self):
        """Test get_genres utility function"""
        genres = get_genres()
        self.assertIsInstance(genres, list)
        self.assertIn('Action', genres)
        self.assertIn('Drama', genres)
        self.assertIn('Crime', genres)

    def test_filter_movies_by_genre(self):
        """Test filtering movies by genre"""
        action_movies = filter_movies(genre='Action')
        for movie in action_movies:
            self.assertEqual(movie['genre'], 'Action')

    def test_filter_movies_by_rating(self):
        """Test filtering movies by minimum rating"""
        high_rated_movies = filter_movies(min_rating=9.0)
        for movie in high_rated_movies:
            self.assertGreaterEqual(movie['rating'], 9.0)

    def test_filter_movies_by_year_range(self):
        """Test filtering movies by year range"""
        movies_2000s = filter_movies(year_from=2000, year_to=2010)
        for movie in movies_2000s:
            self.assertGreaterEqual(movie['year'], 2000)
            self.assertLessEqual(movie['year'], 2010)

    def test_filter_movies_combined(self):
        """Test filtering movies with multiple criteria"""
        filtered_movies = filter_movies(
            genre='Drama',
            min_rating=8.5,
            year_from=1990,
            year_to=2000
        )
        for movie in filtered_movies:
            self.assertEqual(movie['genre'], 'Drama')
            self.assertGreaterEqual(movie['rating'], 8.5)
            self.assertGreaterEqual(movie['year'], 1990)
            self.assertLessEqual(movie['year'], 2000)

    def test_search_functionality(self):
        """Test search functionality in movies"""
        # Test title search
        godfather_results = [movie for movie in MOVIES 
                           if 'godfather' in movie['title'].lower()]
        self.assertTrue(len(godfather_results) > 0)
        
        # Test description search
        space_results = [movie for movie in MOVIES 
                        if 'space' in movie['description'].lower()]
        # This might be 0 depending on our movie database

    def test_movie_data_integrity(self):
        """Test that all movies have required fields"""
        required_fields = ['id', 'title', 'genre', 'year', 'rating', 'description', 'poster']
        for movie in MOVIES:
            for field in required_fields:
                self.assertIn(field, movie)
                self.assertIsNotNone(movie[field])

    def test_movie_ratings_valid(self):
        """Test that all movie ratings are valid numbers"""
        for movie in MOVIES:
            self.assertIsInstance(movie['rating'], (int, float))
            self.assertGreaterEqual(movie['rating'], 0)
            self.assertLessEqual(movie['rating'], 10)

    def test_movie_years_valid(self):
        """Test that all movie years are valid"""
        for movie in MOVIES:
            self.assertIsInstance(movie['year'], int)
            self.assertGreaterEqual(movie['year'], 1900)
            self.assertLessEqual(movie['year'], 2024)

    def test_unique_movie_ids(self):
        """Test that all movie IDs are unique"""
        movie_ids = [movie['id'] for movie in MOVIES]
        self.assertEqual(len(movie_ids), len(set(movie_ids)))

    def test_recommendations_form_validation(self):
        """Test recommendations form with various inputs"""
        # Test with all genres
        response = self.app.post('/recommendations', data={'genre': 'All'})
        self.assertEqual(response.status_code, 200)
        
        # Test with specific genre
        response = self.app.post('/recommendations', data={'genre': 'Sci-Fi'})
        self.assertEqual(response.status_code, 200)
        
        # Test with rating filter
        response = self.app.post('/recommendations', data={'min_rating': '8.0'})
        self.assertEqual(response.status_code, 200)

    def test_error_handling(self):
        """Test error handling for invalid routes"""
        response = self.app.get('/nonexistent-route')
        self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()