import os
import tempfile
import pytest
from app import app, get_db, init_db, set_setting
from werkzeug.security import generate_password_hash


@pytest.fixture
def client():
    """Create a test client with a temporary database."""
    db_fd, db_path = tempfile.mkstemp()
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test-secret-key'

    # Override the DATABASE path
    import app as app_module
    original_db = app_module.DATABASE
    app_module.DATABASE = db_path

    with app.test_client() as client:
        with app.app_context():
            app_module.DATABASE = db_path
            init_db()
        yield client

    app_module.DATABASE = original_db
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def setup_client(client):
    """Create a test client with initial setup complete."""
    import app as app_module
    with app.app_context():
        set_setting('dj_name', 'Test DJ')
        set_setting('admin_password_hash', generate_password_hash('testpass'))
        set_setting('min_tip_amount', '5.00')
    return client


def login(client, password='testpass'):
    """Helper to log in."""
    return client.post('/admin/login', data={
        'password': password
    }, follow_redirects=True)


class TestSetup:
    """Tests for the first-run setup flow."""

    def test_redirect_to_setup_when_not_configured(self, client):
        """Root should redirect to setup when no admin password exists."""
        resp = client.get('/')
        assert resp.status_code == 302
        assert '/setup' in resp.headers['Location']

    def test_setup_page_renders(self, client):
        """Setup page should render when not configured."""
        resp = client.get('/setup')
        assert resp.status_code == 200
        assert b'setup' in resp.data.lower() or b'Setup' in resp.data

    def test_setup_submission(self, client):
        """Setup should create the admin user and settings."""
        resp = client.post('/setup', data={
            'dj_name': 'DJ Test',
            'password': 'mypassword',
            'confirm_password': 'mypassword',
            'min_tip_amount': '10.00'
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'DJ Test' in resp.data or b'Dashboard' in resp.data

    def test_setup_password_mismatch(self, client):
        """Setup should reject mismatched passwords."""
        resp = client.post('/setup', data={
            'dj_name': 'DJ Test',
            'password': 'password1',
            'confirm_password': 'password2',
            'min_tip_amount': '5.00'
        }, follow_redirects=True)
        assert b'match' in resp.data.lower()

    def test_setup_redirects_if_already_done(self, setup_client):
        """Setup page should redirect if already configured."""
        resp = setup_client.get('/setup')
        assert resp.status_code == 302


class TestAdminAuth:
    """Tests for admin authentication."""

    def test_login_page_renders(self, setup_client):
        """Login page should render."""
        resp = setup_client.get('/admin/login')
        assert resp.status_code == 200
        assert b'password' in resp.data.lower()

    def test_login_success(self, setup_client):
        """Correct password should log in."""
        resp = login(setup_client, 'testpass')
        assert resp.status_code == 200
        assert b'Dashboard' in resp.data

    def test_login_failure(self, setup_client):
        """Wrong password should show error."""
        resp = login(setup_client, 'wrongpass')
        assert resp.status_code == 200
        assert b'Invalid' in resp.data or b'invalid' in resp.data

    def test_logout(self, setup_client):
        """Logout should end the session."""
        login(setup_client, 'testpass')
        resp = setup_client.get('/admin/logout', follow_redirects=True)
        assert resp.status_code == 200
        assert b'password' in resp.data.lower()

    def test_dashboard_requires_login(self, setup_client):
        """Dashboard should redirect to login if not authenticated."""
        resp = setup_client.get('/admin/dashboard')
        assert resp.status_code == 302
        assert '/admin/login' in resp.headers['Location']


class TestAdminSettings:
    """Tests for admin settings."""

    def test_settings_page(self, setup_client):
        """Settings page should show current settings."""
        login(setup_client, 'testpass')
        resp = setup_client.get('/admin/settings')
        assert resp.status_code == 200
        assert b'Test DJ' in resp.data

    def test_update_settings(self, setup_client):
        """Should be able to update DJ name and min tip."""
        login(setup_client, 'testpass')
        resp = setup_client.post('/admin/settings', data={
            'dj_name': 'DJ Updated',
            'min_tip_amount': '10.00',
            'new_password': '',
            'confirm_password': ''
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'Settings updated' in resp.data or b'DJ Updated' in resp.data


class TestAdminProviders:
    """Tests for payment provider management."""

    def test_providers_page(self, setup_client):
        """Providers page should render."""
        login(setup_client, 'testpass')
        resp = setup_client.get('/admin/providers')
        assert resp.status_code == 200

    def test_add_provider(self, setup_client):
        """Should be able to add a payment provider."""
        login(setup_client, 'testpass')
        resp = setup_client.post('/admin/providers', data={
            'action': 'add',
            'name': 'Venmo',
            'handle': '@testdj'
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'Venmo' in resp.data

    def test_toggle_provider(self, setup_client):
        """Should be able to toggle a provider."""
        login(setup_client, 'testpass')
        # First add a provider
        setup_client.post('/admin/providers', data={
            'action': 'add',
            'name': 'CashApp',
            'handle': '$testdj'
        })
        # Toggle it
        resp = setup_client.post('/admin/providers', data={
            'action': 'toggle',
            'provider_id': '1'
        }, follow_redirects=True)
        assert resp.status_code == 200

    def test_delete_provider(self, setup_client):
        """Should be able to delete a provider."""
        login(setup_client, 'testpass')
        # First add a provider
        setup_client.post('/admin/providers', data={
            'action': 'add',
            'name': 'Zelle',
            'handle': 'test@email.com'
        })
        # Delete it
        resp = setup_client.post('/admin/providers', data={
            'action': 'delete',
            'provider_id': '1'
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'removed' in resp.data.lower() or b'Removed' in resp.data


class TestAdminEvents:
    """Tests for event management."""

    def test_events_page(self, setup_client):
        """Events page should render."""
        login(setup_client, 'testpass')
        resp = setup_client.get('/admin/events')
        assert resp.status_code == 200

    def test_create_event(self, setup_client):
        """Should be able to create an event."""
        login(setup_client, 'testpass')
        resp = setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'Friday Night',
            'date': '2024-12-20'
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'Friday Night' in resp.data

    def test_toggle_event(self, setup_client):
        """Should be able to toggle an event."""
        login(setup_client, 'testpass')
        setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'Test Event',
            'date': '2024-12-20'
        })
        resp = setup_client.post('/admin/events', data={
            'action': 'toggle',
            'event_id': '1'
        }, follow_redirects=True)
        assert resp.status_code == 200

    def test_delete_event(self, setup_client):
        """Should be able to delete an event."""
        login(setup_client, 'testpass')
        setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'To Delete',
            'date': '2024-12-20'
        })
        resp = setup_client.post('/admin/events', data={
            'action': 'delete',
            'event_id': '1'
        }, follow_redirects=True)
        assert resp.status_code == 200


class TestPublicRequests:
    """Tests for the public request submission flow."""

    def _create_event(self, client):
        """Helper to create an event."""
        login(client, 'testpass')
        client.post('/admin/events', data={
            'action': 'create',
            'name': 'Test Gig',
            'date': '2024-12-20'
        })
        # Add a provider
        client.post('/admin/providers', data={
            'action': 'add',
            'name': 'Venmo',
            'handle': '@testdj'
        })
        # Logout to test as public user
        client.get('/admin/logout')

    def test_public_event_page(self, setup_client):
        """Public event page should show event details."""
        self._create_event(setup_client)
        resp = setup_client.get('/event/1')
        assert resp.status_code == 200
        assert b'Test DJ' in resp.data
        assert b'Test Gig' in resp.data
        assert b'Venmo' in resp.data

    def test_public_event_not_found(self, setup_client):
        """Non-existent event should return 404."""
        resp = setup_client.get('/event/999')
        assert resp.status_code == 404

    def test_submit_request_success(self, setup_client):
        """Valid request should be submitted."""
        self._create_event(setup_client)
        resp = setup_client.post('/event/1/request', data={
            'song_title': 'Bohemian Rhapsody',
            'artist': 'Queen',
            'tip_amount': '10.00',
            'tip_confirmed': '1'
        })
        assert resp.status_code == 200
        assert b'Submitted' in resp.data or b'submitted' in resp.data

    def test_submit_request_missing_title(self, setup_client):
        """Request without song title should fail."""
        self._create_event(setup_client)
        resp = setup_client.post('/event/1/request', data={
            'song_title': '',
            'artist': 'Queen',
            'tip_amount': '10.00',
            'tip_confirmed': '1'
        })
        assert resp.status_code == 200
        assert b'required' in resp.data.lower()

    def test_submit_request_no_tip_confirmation(self, setup_client):
        """Request without tip confirmation should fail."""
        self._create_event(setup_client)
        resp = setup_client.post('/event/1/request', data={
            'song_title': 'Song',
            'artist': 'Artist',
            'tip_amount': '10.00'
        })
        assert resp.status_code == 200
        assert b'confirm' in resp.data.lower()

    def test_submit_request_tip_too_low(self, setup_client):
        """Request with tip below minimum should fail."""
        self._create_event(setup_client)
        resp = setup_client.post('/event/1/request', data={
            'song_title': 'Song',
            'artist': 'Artist',
            'tip_amount': '1.00',
            'tip_confirmed': '1'
        })
        assert resp.status_code == 200
        assert b'Minimum' in resp.data or b'minimum' in resp.data


class TestAdminRequests:
    """Tests for the admin request queue."""

    def _setup_with_request(self, client):
        """Create event and add a request."""
        login(client, 'testpass')
        client.post('/admin/events', data={
            'action': 'create',
            'name': 'Test Event',
            'date': '2024-12-20'
        })
        client.post('/admin/providers', data={
            'action': 'add',
            'name': 'Venmo',
            'handle': '@dj'
        })
        client.get('/admin/logout')
        # Submit a request as public user
        client.post('/event/1/request', data={
            'song_title': 'Test Song',
            'artist': 'Test Artist',
            'tip_amount': '5.00',
            'tip_confirmed': '1'
        })
        # Log back in as admin
        login(client, 'testpass')

    def test_view_requests(self, setup_client):
        """Admin should see request queue."""
        self._setup_with_request(setup_client)
        resp = setup_client.get('/admin/events/1/requests')
        assert resp.status_code == 200
        assert b'Test Song' in resp.data
        assert b'Test Artist' in resp.data

    def test_mark_played(self, setup_client):
        """Admin should mark a request as played."""
        self._setup_with_request(setup_client)
        resp = setup_client.post('/admin/requests/1/played', follow_redirects=True)
        assert resp.status_code == 200
        assert b'played' in resp.data.lower()

    def test_dismiss_request(self, setup_client):
        """Admin should dismiss a request."""
        self._setup_with_request(setup_client)
        resp = setup_client.post('/admin/requests/1/dismiss', follow_redirects=True)
        assert resp.status_code == 200
        assert b'dismiss' in resp.data.lower()


class TestQRCode:
    """Tests for QR code generation."""

    def test_qr_page(self, setup_client):
        """QR page should show for an event."""
        login(setup_client, 'testpass')
        setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'QR Event',
            'date': '2024-12-20'
        })
        resp = setup_client.get('/admin/events/1/qr')
        assert resp.status_code == 200
        assert b'QR' in resp.data

    def test_qr_download_png(self, setup_client):
        """QR download should return a PNG image."""
        login(setup_client, 'testpass')
        setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'QR Event',
            'date': '2024-12-20'
        })
        resp = setup_client.get('/admin/events/1/qr.png')
        assert resp.status_code == 200
        assert resp.content_type == 'image/png'
        # PNG magic bytes
        assert resp.data[:4] == b'\x89PNG'

    def test_qr_not_found(self, setup_client):
        """QR for non-existent event should return 404."""
        login(setup_client, 'testpass')
        resp = setup_client.get('/admin/events/999/qr')
        assert resp.status_code == 404
