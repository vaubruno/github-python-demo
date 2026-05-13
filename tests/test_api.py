import pytest
from app import create_app
from models import db, DJSettings


@pytest.fixture
def client():
    """Create a test client with an in-memory SQLite database."""
    app = create_app({
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'TESTING': True
    })

    with app.test_client() as test_client:
        with app.app_context():
            # Default settings are created by create_app, but let's update them
            settings = DJSettings.query.first()
            settings.venmo_username = 'testdj'
            settings.dj_name = 'Test DJ'
            settings.message_to_fans = 'Welcome!'
            db.session.commit()
        yield test_client


class TestCreateRequest:
    def test_create_request_success(self, client):
        response = client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0,
            'requester_name': 'John'
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data['artist'] == 'Daft Punk'
        assert data['song_name'] == 'Get Lucky'
        assert data['tip_amount'] == 10.0
        assert data['requester_name'] == 'John'
        assert data['status'] == 'pending'
        assert 'id' in data
        assert 'created_at' in data

    def test_create_request_without_requester_name(self, client):
        response = client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 5.0
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data['requester_name'] is None

    def test_create_request_missing_fields(self, client):
        response = client.post('/api/requests', json={
            'artist': 'Daft Punk'
        })
        assert response.status_code == 400

    def test_create_request_no_body(self, client):
        response = client.post('/api/requests',
                               content_type='application/json')
        assert response.status_code == 400

    def test_create_request_negative_tip_amount(self, client):
        response = client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': -5.0,
            'requester_name': 'John'
        })
        assert response.status_code == 400
        data = response.get_json()
        assert 'tip_amount' in data['error']

    def test_create_request_zero_tip_amount(self, client):
        response = client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 0,
            'requester_name': 'John'
        })
        assert response.status_code == 400
        data = response.get_json()
        assert 'tip_amount' in data['error']

    def test_create_request_overlength_artist(self, client):
        response = client.post('/api/requests', json={
            'artist': 'A' * 201,
            'song_name': 'Get Lucky',
            'tip_amount': 10.0,
            'requester_name': 'John'
        })
        assert response.status_code == 400
        data = response.get_json()
        assert 'artist' in data['error']

    def test_create_request_overlength_song_name(self, client):
        response = client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'S' * 201,
            'tip_amount': 10.0,
            'requester_name': 'John'
        })
        assert response.status_code == 400
        data = response.get_json()
        assert 'song_name' in data['error']

    def test_create_request_overlength_requester_name(self, client):
        response = client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0,
            'requester_name': 'J' * 101
        })
        assert response.status_code == 400
        data = response.get_json()
        assert 'requester_name' in data['error']


class TestListRequests:
    def test_list_requests_empty(self, client):
        response = client.get('/api/requests')
        assert response.status_code == 200
        assert response.get_json() == []

    def test_list_requests(self, client):
        client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0
        })
        client.post('/api/requests', json={
            'artist': 'The Weeknd',
            'song_name': 'Blinding Lights',
            'tip_amount': 5.0
        })

        response = client.get('/api/requests')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2

    def test_list_requests_filter_by_status(self, client):
        client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0
        })
        client.post('/api/requests', json={
            'artist': 'The Weeknd',
            'song_name': 'Blinding Lights',
            'tip_amount': 5.0
        })

        # Update one to played
        client.patch('/api/requests/1', json={'status': 'played'},
                     headers={'X-DJ-Password': 'djadmin'})

        response = client.get('/api/requests?status=pending')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]['artist'] == 'The Weeknd'


class TestUpdateRequest:
    def test_update_request_status(self, client):
        client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0
        })

        response = client.patch('/api/requests/1',
                                json={'status': 'played'},
                                headers={'X-DJ-Password': 'djadmin'})
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'played'

    def test_update_request_dismissed(self, client):
        client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0
        })

        response = client.patch('/api/requests/1',
                                json={'status': 'dismissed'},
                                headers={'X-DJ-Password': 'djadmin'})
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'dismissed'

    def test_update_request_invalid_status(self, client):
        client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0
        })

        response = client.patch('/api/requests/1',
                                json={'status': 'invalid'},
                                headers={'X-DJ-Password': 'djadmin'})
        assert response.status_code == 400

    def test_update_request_not_found(self, client):
        response = client.patch('/api/requests/999',
                                json={'status': 'played'},
                                headers={'X-DJ-Password': 'djadmin'})
        assert response.status_code == 404

    def test_update_request_no_password(self, client):
        client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0
        })

        response = client.patch('/api/requests/1',
                                json={'status': 'played'})
        assert response.status_code == 401

    def test_update_request_wrong_password(self, client):
        client.post('/api/requests', json={
            'artist': 'Daft Punk',
            'song_name': 'Get Lucky',
            'tip_amount': 10.0
        })

        response = client.patch('/api/requests/1',
                                json={'status': 'played'},
                                headers={'X-DJ-Password': 'wrongpass'})
        assert response.status_code == 401


class TestSettings:
    def test_get_settings(self, client):
        response = client.get('/api/settings')
        assert response.status_code == 200
        data = response.get_json()
        assert data['dj_name'] == 'Test DJ'
        assert data['venmo_username'] == 'testdj'
        assert data['min_tip_amount'] == 5.0
        assert data['message_to_fans'] == 'Welcome!'

    def test_update_settings_with_password(self, client):
        response = client.put('/api/settings',
                              json={
                                  'dj_name': 'DJ Awesome',
                                  'venmo_username': 'djawesome',
                                  'min_tip_amount': 10.0,
                                  'message_to_fans': 'Request your faves!'
                              },
                              headers={'X-DJ-Password': 'djadmin'})
        assert response.status_code == 200
        data = response.get_json()
        assert data['dj_name'] == 'DJ Awesome'
        assert data['venmo_username'] == 'djawesome'
        assert data['min_tip_amount'] == 10.0
        assert data['message_to_fans'] == 'Request your faves!'

    def test_update_settings_partial(self, client):
        response = client.put('/api/settings',
                              json={'dj_name': 'DJ Cool'},
                              headers={'X-DJ-Password': 'djadmin'})
        assert response.status_code == 200
        data = response.get_json()
        assert data['dj_name'] == 'DJ Cool'
        # Other fields should remain unchanged
        assert data['venmo_username'] == 'testdj'

    def test_update_settings_no_password(self, client):
        response = client.put('/api/settings',
                              json={'dj_name': 'DJ Awesome'})
        assert response.status_code == 401

    def test_update_settings_wrong_password(self, client):
        response = client.put('/api/settings',
                              json={'dj_name': 'DJ Awesome'},
                              headers={'X-DJ-Password': 'wrongpass'})
        assert response.status_code == 401


class TestAuth:
    def test_verify_correct_password(self, client):
        response = client.post('/api/auth/verify',
                               json={'password': 'djadmin'})
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True

    def test_verify_wrong_password(self, client):
        response = client.post('/api/auth/verify',
                               json={'password': 'wrongpass'})
        assert response.status_code == 401
        data = response.get_json()
        assert data['success'] is False

    def test_verify_no_password(self, client):
        response = client.post('/api/auth/verify', json={})
        assert response.status_code == 400


class TestFrontendServing:
    def test_catch_all_serves_index_html(self, client):
        response = client.get('/')
        assert response.status_code == 200
        # If frontend is built, it serves the index.html
        # If not built, it returns a JSON message
        data = response.get_json()
        if data is not None:
            assert 'message' in data
        else:
            # Frontend is built, HTML is served
            assert b'<!doctype html>' in response.data.lower() or b'<html' in response.data.lower()
