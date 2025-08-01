# 🎬 MovieFinder - Movie Recommendation Webapp

A beautiful and intuitive web application for discovering your next favorite movie. Built with Flask and featuring a modern, responsive design.

## ✨ Features

- **Smart Recommendations**: Get personalized movie suggestions based on genre, rating, and release year
- **Advanced Search**: Find movies by title, description, or keywords
- **Movie Details**: Detailed information for each movie including ratings, descriptions, and similar recommendations
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile devices
- **Modern UI**: Beautiful gradient backgrounds, smooth animations, and intuitive navigation

## 🚀 Quick Start

### Prerequisites

- Python 3.7+
- Flask 2.3.3+

### Installation

1. Clone or download the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Open your browser and navigate to `http://localhost:5000`

## 🎯 How to Use

### 1. Browse Featured Movies
- Visit the homepage to see a curated selection of featured movies
- Click on genre buttons for quick filtering
- Use the search bar to find specific movies

### 2. Get Recommendations
- Navigate to the "Recommendations" page
- Set your preferences:
  - **Genre**: Choose from Action, Crime, Drama, Romance, Sci-Fi
  - **Minimum Rating**: Filter by movie ratings (7.0+ to 9.0+)
  - **Year Range**: Specify release year preferences
- Click "Get Recommendations" to see personalized results

### 3. Explore Movie Details
- Click on any movie card to view detailed information
- See movie ratings, descriptions, and release information
- Discover similar movies in the same genre
- Use the "Random Pick" button for surprise recommendations

### 4. Search Movies
- Use the search bar in the navigation
- Search by movie titles or keywords in descriptions
- Get helpful search tips if no results are found

## 🏗️ Project Structure

```
moviefinder/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── test_app.py           # Unit tests
├── README.md             # Project documentation
└── templates/            # HTML templates
    ├── index.html        # Homepage
    ├── recommendations.html # Recommendation page
    ├── movie_detail.html # Movie detail page
    ├── search.html       # Search results page
    ├── about.html        # About page
    └── 404.html          # Error page
```

## 🎬 Movie Database

The application includes a curated collection of 12 popular movies across various genres:

- **Action**: The Dark Knight, The Avengers
- **Crime**: The Godfather, Pulp Fiction, Goodfellas
- **Drama**: The Shawshank Redemption, Forrest Gump
- **Romance**: Titanic, Casablanca
- **Sci-Fi**: Inception, The Matrix, Avatar

Each movie includes:
- Title and release year
- Genre classification
- IMDb-style rating
- Detailed description
- Placeholder poster image

## 🔧 API Endpoints

### Web Routes
- `GET /` - Homepage with featured movies
- `GET /recommendations` - Recommendation form
- `POST /recommendations` - Filtered recommendations
- `GET /movie/<id>` - Movie detail page
- `GET /search` - Search results
- `GET /about` - About page

### API Routes
- `GET /api/random` - Returns a random movie in JSON format

## 🧪 Testing

Run the test suite to verify functionality:

```bash
python test_app.py
```

The test suite includes:
- Route testing for all endpoints
- Form submission validation
- Movie filtering logic verification
- Search functionality testing
- Data integrity checks
- Error handling validation

## 🎨 Design Features

- **Modern Gradient Background**: Beautiful purple-blue gradient
- **Glass Morphism Effects**: Translucent elements with backdrop blur
- **Responsive Grid Layout**: Adapts to different screen sizes
- **Smooth Animations**: Hover effects and transitions
- **Accessible Design**: High contrast and readable typography
- **Mobile-First Approach**: Optimized for mobile devices

## 🔮 Future Enhancements

Potential improvements for future versions:
- User accounts and personalized recommendations
- Movie ratings and reviews system
- Integration with external movie APIs (TMDB, OMDB)
- Advanced filtering options (director, actors, runtime)
- Watchlist functionality
- Social sharing features

## 🤝 Contributing

This is a demonstration project, but suggestions and improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Movie data curated from popular film databases
- Design inspired by modern streaming platforms
- Built with Flask web framework
- Responsive design using CSS Grid and Flexbox

---

**Enjoy discovering your next favorite movie! 🍿**