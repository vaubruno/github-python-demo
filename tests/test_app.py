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
    # Use app.config for DATABASE path (Issue #6 - no module monkey-patching)
    app.config['DATABASE'] = db_path

    with app.test_client() as client:
        with app.app_context():
            init_db()
        yield client

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def setup_client(client):
    """Create a test client with initial setup complete."""
    with app.app_context():
        set_setting('dj_name', 'Test DJ')
        set_setting('admin_password_hash', generate_password_hash('testpass'))
        set_setting('min_tip_amount', '5.00')
    return client


def get_csrf_token(client):
    """Helper to get a CSRF token by making a GET request."""
    # The token is generated when any page is visited that triggers session creation
    with client.session_transaction() as sess:
        import secrets
        if '_csrf_token' not in sess:
            sess['_csrf_token'] = secrets.token_hex(32)
        return sess['_csrf_token']


def login(client, password='testpass'):
    """Helper to log in."""
    token = get_csrf_token(client)
    return client.post('/admin/login', data={
        'password': password,
        '_csrf_token': token
    }, follow_redirects=True)


def logout(client):
    """Helper to log out via POST."""
    token = get_csrf_token(client)
    return client.post('/admin/logout', data={
        '_csrf_token': token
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
        token = get_csrf_token(client)
        resp = client.post('/setup', data={
            'dj_name': 'DJ Test',
            'password': 'mypassword',
            'confirm_password': 'mypassword',
            'min_tip_amount': '10.00',
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'DJ Test' in resp.data or b'Dashboard' in resp.data

    def test_setup_password_mismatch(self, client):
        """Setup should reject mismatched passwords."""
        token = get_csrf_token(client)
        resp = client.post('/setup', data={
            'dj_name': 'DJ Test',
            'password': 'password1',
            'confirm_password': 'password2',
            'min_tip_amount': '5.00',
            '_csrf_token': token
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
        """Logout should end the session (via POST)."""
        login(setup_client, 'testpass')
        resp = logout(setup_client)
        assert resp.status_code == 200
        assert b'password' in resp.data.lower()

    def test_logout_get_not_allowed(self, setup_client):
        """GET on /admin/logout should return 405."""
        login(setup_client, 'testpass')
        resp = setup_client.get('/admin/logout')
        assert resp.status_code == 405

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
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/settings', data={
            'dj_name': 'DJ Updated',
            'min_tip_amount': '10.00',
            'new_password': '',
            'confirm_password': '',
            '_csrf_token': token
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
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/providers', data={
            'action': 'add',
            'name': 'Venmo',
            'handle': '@testdj',
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'Venmo' in resp.data

    def test_toggle_provider(self, setup_client):
        """Should be able to toggle a provider."""
        login(setup_client, 'testpass')
        token = get_csrf_token(setup_client)
        # First add a provider
        setup_client.post('/admin/providers', data={
            'action': 'add',
            'name': 'CashApp',
            'handle': '$testdj',
            '_csrf_token': token
        })
        # Toggle it
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/providers', data={
            'action': 'toggle',
            'provider_id': '1',
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200

    def test_delete_provider(self, setup_client):
        """Should be able to delete a provider."""
        login(setup_client, 'testpass')
        token = get_csrf_token(setup_client)
        # First add a provider
        setup_client.post('/admin/providers', data={
            'action': 'add',
            'name': 'Zelle',
            'handle': 'test@email.com',
            '_csrf_token': token
        })
        # Delete it
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/providers', data={
            'action': 'delete',
            'provider_id': '1',
            '_csrf_token': token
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
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'Friday Night',
            'date': '2024-12-20',
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'Friday Night' in resp.data

    def test_toggle_event(self, setup_client):
        """Should be able to toggle an event."""
        login(setup_client, 'testpass')
        token = get_csrf_token(setup_client)
        setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'Test Event',
            'date': '2024-12-20',
            '_csrf_token': token
        })
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/events', data={
            'action': 'toggle',
            'event_id': '1',
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200

    def test_delete_event(self, setup_client):
        """Should be able to delete an event."""
        login(setup_client, 'testpass')
        token = get_csrf_token(setup_client)
        setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'To Delete',
            'date': '2024-12-20',
            '_csrf_token': token
        })
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/events', data={
            'action': 'delete',
            'event_id': '1',
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200


class TestPublicRequests:
    """Tests for the public request submission flow."""

    def _create_event(self, client):
        """Helper to create an event."""
        login(client, 'testpass')
        token = get_csrf_token(client)
        client.post('/admin/events', data={
            'action': 'create',
            'name': 'Test Gig',
            'date': '2024-12-20',
            '_csrf_token': token
        })
        # Add a provider
        token = get_csrf_token(client)
        client.post('/admin/providers', data={
            'action': 'add',
            'name': 'Venmo',
            'handle': '@testdj',
            '_csrf_token': token
        })
        # Logout to test as public user
        logout(client)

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
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/event/1/request', data={
            'song_title': 'Bohemian Rhapsody',
            'artist': 'Queen',
            'tip_amount': '10.00',
            'tip_confirmed': '1',
            '_csrf_token': token
        })
        assert resp.status_code == 200
        assert b'Submitted' in resp.data or b'submitted' in resp.data

    def test_submit_request_missing_title(self, setup_client):
        """Request without song title should fail."""
        self._create_event(setup_client)
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/event/1/request', data={
            'song_title': '',
            'artist': 'Queen',
            'tip_amount': '10.00',
            'tip_confirmed': '1',
            '_csrf_token': token
        })
        assert resp.status_code == 200
        assert b'required' in resp.data.lower()

    def test_submit_request_no_tip_confirmation(self, setup_client):
        """Request without tip confirmation should fail."""
        self._create_event(setup_client)
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/event/1/request', data={
            'song_title': 'Song',
            'artist': 'Artist',
            'tip_amount': '10.00',
            '_csrf_token': token
        })
        assert resp.status_code == 200
        assert b'confirm' in resp.data.lower()

    def test_submit_request_tip_too_low(self, setup_client):
        """Request with tip below minimum should fail."""
        self._create_event(setup_client)
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/event/1/request', data={
            'song_title': 'Song',
            'artist': 'Artist',
            'tip_amount': '1.00',
            'tip_confirmed': '1',
            '_csrf_token': token
        })
        assert resp.status_code == 200
        assert b'Minimum' in resp.data or b'minimum' in resp.data

    def test_submit_request_title_too_long(self, setup_client):
        """Request with very long song title should be truncated."""
        self._create_event(setup_client)
        token = get_csrf_token(setup_client)
        long_title = 'A' * 500
        resp = setup_client.post('/event/1/request', data={
            'song_title': long_title,
            'artist': 'Queen',
            'tip_amount': '10.00',
            'tip_confirmed': '1',
            '_csrf_token': token
        })
        assert resp.status_code == 200
        # Should succeed (truncated to 200 chars)
        assert b'Submitted' in resp.data or b'submitted' in resp.data


class TestAdminRequests:
    """Tests for the admin request queue."""

    def _setup_with_request(self, client):
        """Create event and add a request."""
        login(client, 'testpass')
        token = get_csrf_token(client)
        client.post('/admin/events', data={
            'action': 'create',
            'name': 'Test Event',
            'date': '2024-12-20',
            '_csrf_token': token
        })
        token = get_csrf_token(client)
        client.post('/admin/providers', data={
            'action': 'add',
            'name': 'Venmo',
            'handle': '@dj',
            '_csrf_token': token
        })
        logout(client)
        # Submit a request as public user
        token = get_csrf_token(client)
        client.post('/event/1/request', data={
            'song_title': 'Test Song',
            'artist': 'Test Artist',
            'tip_amount': '5.00',
            'tip_confirmed': '1',
            '_csrf_token': token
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
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/requests/1/played', data={
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'played' in resp.data.lower()

    def test_dismiss_request(self, setup_client):
        """Admin should dismiss a request."""
        self._setup_with_request(setup_client)
        token = get_csrf_token(setup_client)
        resp = setup_client.post('/admin/requests/1/dismiss', data={
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'dismiss' in resp.data.lower()


class TestQRCode:
    """Tests for QR code generation."""

    def test_qr_page(self, setup_client):
        """QR page should show for an event."""
        login(setup_client, 'testpass')
        token = get_csrf_token(setup_client)
        setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'QR Event',
            'date': '2024-12-20',
            '_csrf_token': token
        })
        resp = setup_client.get('/admin/events/1/qr')
        assert resp.status_code == 200
        assert b'QR' in resp.data

    def test_qr_download_png(self, setup_client):
        """QR download should return a PNG image."""
        login(setup_client, 'testpass')
        token = get_csrf_token(setup_client)
        setup_client.post('/admin/events', data={
            'action': 'create',
            'name': 'QR Event',
            'date': '2024-12-20',
            '_csrf_token': token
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


class TestCSRFProtection:
    """Tests that CSRF protection works."""

    def test_post_without_csrf_token_returns_403(self, setup_client):
        """POST without CSRF token should be rejected."""
        login(setup_client, 'testpass')
        resp = setup_client.post('/admin/settings', data={
            'dj_name': 'Hacker DJ',
            'min_tip_amount': '0.01',
            'new_password': '',
            'confirm_password': ''
        })
        assert resp.status_code == 403

    def test_post_with_invalid_csrf_token_returns_403(self, setup_client):
        """POST with wrong CSRF token should be rejected."""
        login(setup_client, 'testpass')
        resp = setup_client.post('/admin/settings', data={
            'dj_name': 'Hacker DJ',
            'min_tip_amount': '0.01',
            'new_password': '',
            'confirm_password': '',
            '_csrf_token': 'invalid-token-value'
        })
        assert resp.status_code == 403


class TestInputLengthLimits:
    """Tests for input length validation (Issue #5)."""

    def test_dj_name_truncated(self, client):
        """DJ name should be truncated to max length."""
        token = get_csrf_token(client)
        long_name = 'D' * 200
        resp = client.post('/setup', data={
            'dj_name': long_name,
            'password': 'testpass',
            'confirm_password': 'testpass',
            'min_tip_amount': '5.00',
            '_csrf_token': token
        }, follow_redirects=True)
        assert resp.status_code == 200
        # Verify it was stored truncated
        with app.app_context():
            from app import get_setting
            stored_name = get_setting('dj_name')
            assert len(stored_name) == 100
