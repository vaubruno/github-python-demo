#!/usr/bin/env python3
"""
Simple test runner and app validator for MovieFinder webapp
"""

import sys
import importlib.util
import traceback

def test_import():
    """Test if the app can be imported without errors"""
    try:
        import app
        print("✅ App imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import app: {e}")
        traceback.print_exc()
        return False

def test_basic_functionality():
    """Test basic app functionality"""
    try:
        from app import app, MOVIES, get_genres, filter_movies
        
        # Test movie data
        assert len(MOVIES) > 0, "No movies in database"
        print(f"✅ Movie database loaded: {len(MOVIES)} movies")
        
        # Test genres function
        genres = get_genres()
        assert len(genres) > 0, "No genres found"
        print(f"✅ Genres loaded: {', '.join(genres)}")
        
        # Test filtering
        action_movies = filter_movies(genre='Action')
        print(f"✅ Filtering works: Found {len(action_movies)} Action movies")
        
        # Test app creation
        assert app is not None, "Flask app not created"
        print("✅ Flask app created successfully")
        
        return True
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        traceback.print_exc()
        return False

def test_routes():
    """Test if routes are properly configured"""
    try:
        from app import app
        
        with app.test_client() as client:
            # Test home page
            response = client.get('/')
            assert response.status_code == 200, f"Home page failed: {response.status_code}"
            print("✅ Home page route works")
            
            # Test recommendations page
            response = client.get('/recommendations')
            assert response.status_code == 200, f"Recommendations page failed: {response.status_code}"
            print("✅ Recommendations page route works")
            
            # Test movie detail page
            response = client.get('/movie/1')
            assert response.status_code == 200, f"Movie detail page failed: {response.status_code}"
            print("✅ Movie detail page route works")
            
            # Test search page
            response = client.get('/search')
            assert response.status_code == 200, f"Search page failed: {response.status_code}"
            print("✅ Search page route works")
            
            # Test about page
            response = client.get('/about')
            assert response.status_code == 200, f"About page failed: {response.status_code}"
            print("✅ About page route works")
            
            # Test API endpoint
            response = client.get('/api/random')
            assert response.status_code == 200, f"API endpoint failed: {response.status_code}"
            print("✅ API endpoint works")
            
        return True
    except Exception as e:
        print(f"❌ Route testing failed: {e}")
        traceback.print_exc()
        return False

def run_unit_tests():
    """Run the unit tests"""
    try:
        import unittest
        import test_app
        
        # Create test suite
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromModule(test_app)
        
        # Run tests
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        
        if result.wasSuccessful():
            print("✅ All unit tests passed!")
            return True
        else:
            print(f"❌ {len(result.failures)} test(s) failed, {len(result.errors)} error(s)")
            return False
            
    except Exception as e:
        print(f"❌ Unit test execution failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Main test runner"""
    print("🎬 MovieFinder Webapp Test Runner")
    print("=" * 40)
    
    tests = [
        ("Import Test", test_import),
        ("Basic Functionality Test", test_basic_functionality),
        ("Route Test", test_routes),
        ("Unit Tests", run_unit_tests)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed!")
    
    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your MovieFinder webapp is ready to use!")
        print("\n🚀 To start the webapp, run: python app.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())