import os
import io
import sqlite3
import secrets
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, send_file, abort, g
)
from werkzeug.security import generate_password_hash, check_password_hash
import qrcode

# --- Input length limits ---
MAX_DJ_NAME_LENGTH = 100
MAX_SONG_TITLE_LENGTH = 200
MAX_ARTIST_LENGTH = 200
MAX_PROVIDER_NAME_LENGTH = 50
MAX_PROVIDER_HANDLE_LENGTH = 100
MAX_EVENT_NAME_LENGTH = 200

app = Flask(__name__)

# --- Stable secret key (Issue #1) ---
# Use SECRET_KEY env var if available; otherwise generate one and persist it to a file
# so sessions survive restarts and are consistent across workers.
SECRET_KEY_FILE = os.path.join(app.instance_path, '.flask_secret_key')


def _get_stable_secret_key():
    """Get or create a stable secret key persisted to disk."""
    env_key = os.environ.get('SECRET_KEY')
    if env_key:
        return env_key
    os.makedirs(app.instance_path, exist_ok=True)
    if os.path.exists(SECRET_KEY_FILE):
        with open(SECRET_KEY_FILE, 'r') as f:
            return f.read().strip()
    key = secrets.token_hex(32)
    with open(SECRET_KEY_FILE, 'w') as f:
        f.write(key)
    return key


app.secret_key = _get_stable_secret_key()


def get_db():
    """Get a database connection, storing it on Flask's g object for teardown."""
    if 'db' not in g:
        db_path = app.config.get('DATABASE',
                                 os.path.join(app.instance_path, 'djrequests.db'))
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    """Close the database connection at end of request (Issue #2)."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    """Initialize the database schema."""
    os.makedirs(app.instance_path, exist_ok=True)
    db = get_db()
    db.executescript('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS payment_providers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            handle TEXT NOT NULL,
            enabled INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            date TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            song_title TEXT NOT NULL,
            artist TEXT NOT NULL,
            tip_amount REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (event_id) REFERENCES events(id)
        );
    ''')
    db.commit()


def get_setting(key, default=None):
    """Get a setting value from the database."""
    db = get_db()
    row = db.execute('SELECT value FROM settings WHERE key = ?', (key,)).fetchone()
    if row:
        return row['value']
    return default


def set_setting(key, value):
    """Set a setting value in the database."""
    db = get_db()
    db.execute(
        'INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)',
        (key, value)
    )
    db.commit()


def is_setup_complete():
    """Check if initial setup has been completed."""
    return get_setting('admin_password_hash') is not None


# --- CSRF Protection (Issue #3) ---

def generate_csrf_token():
    """Generate and store a CSRF token in the session."""
    if '_csrf_token' not in session:
        session['_csrf_token'] = secrets.token_hex(32)
    return session['_csrf_token']


def validate_csrf_token():
    """Validate CSRF token from form data against session."""
    token = request.form.get('_csrf_token', '')
    if not token or token != session.get('_csrf_token'):
        abort(403)


# Make csrf_token available in all templates
app.jinja_env.globals['csrf_token'] = generate_csrf_token


def login_required(f):
    """Decorator to require admin login."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function


def setup_required(f):
    """Decorator to redirect to setup if not configured."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_setup_complete():
            return redirect(url_for('setup'))
        return f(*args, **kwargs)
    return decorated_function


# --- Setup Route ---

@app.route('/setup', methods=['GET', 'POST'])
def setup():
    """First-run setup page."""
    if is_setup_complete():
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        validate_csrf_token()
        dj_name = request.form.get('dj_name', '').strip()[:MAX_DJ_NAME_LENGTH]
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        min_tip = request.form.get('min_tip_amount', '5.00').strip()

        if not dj_name:
            flash('DJ name is required.', 'error')
            return render_template('setup.html')
        if not password:
            flash('Password is required.', 'error')
            return render_template('setup.html')
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('setup.html')
        if len(password) < 4:
            flash('Password must be at least 4 characters.', 'error')
            return render_template('setup.html')

        try:
            min_tip_val = float(min_tip)
        except ValueError:
            min_tip_val = 5.00

        set_setting('dj_name', dj_name)
        set_setting('admin_password_hash', generate_password_hash(password))
        set_setting('min_tip_amount', str(min_tip_val))

        session['admin_logged_in'] = True
        flash('Setup complete! Welcome, ' + dj_name + '!', 'success')
        return redirect(url_for('admin_dashboard'))

    return render_template('setup.html')


# --- Root Route ---

@app.route('/')
def index():
    """Root page."""
    if not is_setup_complete():
        return redirect(url_for('setup'))
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))
    dj_name = get_setting('dj_name', 'DJ')
    return render_template('index.html', dj_name=dj_name)


# --- Admin Auth ---

@app.route('/admin/login', methods=['GET', 'POST'])
@setup_required
def admin_login():
    """Admin login page."""
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        validate_csrf_token()
        password = request.form.get('password', '')
        stored_hash = get_setting('admin_password_hash')
        if stored_hash and check_password_hash(stored_hash, password):
            session['admin_logged_in'] = True
            flash('Logged in successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid password.', 'error')

    return render_template('admin/login.html')


@app.route('/admin/logout', methods=['POST'])
def admin_logout():
    """Admin logout (POST only - Issue #4)."""
    validate_csrf_token()
    session.pop('admin_logged_in', None)
    flash('Logged out.', 'success')
    return redirect(url_for('admin_login'))


# --- Admin Dashboard ---

@app.route('/admin/dashboard')
@setup_required
@login_required
def admin_dashboard():
    """Admin dashboard overview."""
    db = get_db()
    events = db.execute('SELECT * FROM events ORDER BY created_at DESC').fetchall()
    total_requests = db.execute('SELECT COUNT(*) as cnt FROM requests').fetchone()['cnt']
    pending_requests = db.execute(
        "SELECT COUNT(*) as cnt FROM requests WHERE status = 'pending'"
    ).fetchone()['cnt']

    dj_name = get_setting('dj_name', 'DJ')
    return render_template(
        'admin/dashboard.html',
        events=events,
        total_requests=total_requests,
        pending_requests=pending_requests,
        dj_name=dj_name
    )


# --- Admin Settings ---

@app.route('/admin/settings', methods=['GET', 'POST'])
@setup_required
@login_required
def admin_settings():
    """Admin settings page."""
    if request.method == 'POST':
        validate_csrf_token()
        dj_name = request.form.get('dj_name', '').strip()[:MAX_DJ_NAME_LENGTH]
        min_tip = request.form.get('min_tip_amount', '5.00').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if dj_name:
            set_setting('dj_name', dj_name)

        try:
            min_tip_val = float(min_tip)
            set_setting('min_tip_amount', str(min_tip_val))
        except ValueError:
            flash('Invalid tip amount.', 'error')
            return redirect(url_for('admin_settings'))

        if new_password:
            if new_password != confirm_password:
                flash('Passwords do not match.', 'error')
                return redirect(url_for('admin_settings'))
            if len(new_password) < 4:
                flash('Password must be at least 4 characters.', 'error')
                return redirect(url_for('admin_settings'))
            set_setting('admin_password_hash', generate_password_hash(new_password))

        flash('Settings updated!', 'success')
        return redirect(url_for('admin_settings'))

    dj_name = get_setting('dj_name', '')
    min_tip_amount = get_setting('min_tip_amount', '5.00')
    return render_template(
        'admin/settings.html',
        dj_name=dj_name,
        min_tip_amount=min_tip_amount
    )


# --- Admin Payment Providers ---

@app.route('/admin/providers', methods=['GET', 'POST'])
@setup_required
@login_required
def admin_providers():
    """Manage payment providers."""
    if request.method == 'POST':
        validate_csrf_token()
        db = get_db()
        action = request.form.get('action')

        if action == 'add':
            name = request.form.get('name', '').strip()[:MAX_PROVIDER_NAME_LENGTH]
            handle = request.form.get('handle', '').strip()[:MAX_PROVIDER_HANDLE_LENGTH]
            if name and handle:
                db.execute(
                    'INSERT INTO payment_providers (name, handle, enabled) VALUES (?, ?, 1)',
                    (name, handle)
                )
                db.commit()
                flash('Provider added!', 'success')
            else:
                flash('Name and handle are required.', 'error')

        elif action == 'delete':
            provider_id = request.form.get('provider_id')
            if provider_id:
                db.execute('DELETE FROM payment_providers WHERE id = ?', (provider_id,))
                db.commit()
                flash('Provider removed.', 'success')

        elif action == 'toggle':
            provider_id = request.form.get('provider_id')
            if provider_id:
                db.execute(
                    'UPDATE payment_providers SET enabled = NOT enabled WHERE id = ?',
                    (provider_id,)
                )
                db.commit()
                flash('Provider updated.', 'success')

        return redirect(url_for('admin_providers'))

    db = get_db()
    providers = db.execute('SELECT * FROM payment_providers ORDER BY name').fetchall()
    return render_template('admin/providers.html', providers=providers)


# --- Admin Events ---

@app.route('/admin/events', methods=['GET', 'POST'])
@setup_required
@login_required
def admin_events():
    """Manage events."""
    if request.method == 'POST':
        validate_csrf_token()
        db = get_db()
        action = request.form.get('action')

        if action == 'create':
            name = request.form.get('name', '').strip()[:MAX_EVENT_NAME_LENGTH]
            date = request.form.get('date', '').strip()
            if name and date:
                db.execute(
                    'INSERT INTO events (name, date, active) VALUES (?, ?, 1)',
                    (name, date)
                )
                db.commit()
                flash('Event created!', 'success')
            else:
                flash('Name and date are required.', 'error')

        elif action == 'toggle':
            event_id = request.form.get('event_id')
            if event_id:
                db.execute(
                    'UPDATE events SET active = NOT active WHERE id = ?',
                    (event_id,)
                )
                db.commit()
                flash('Event updated.', 'success')

        elif action == 'delete':
            event_id = request.form.get('event_id')
            if event_id:
                db.execute('DELETE FROM requests WHERE event_id = ?', (event_id,))
                db.execute('DELETE FROM events WHERE id = ?', (event_id,))
                db.commit()
                flash('Event deleted.', 'success')

        return redirect(url_for('admin_events'))

    db = get_db()
    events = db.execute('SELECT * FROM events ORDER BY created_at DESC').fetchall()
    return render_template('admin/events.html', events=events)


# --- Admin Requests Queue ---

@app.route('/admin/events/<int:event_id>/requests')
@setup_required
@login_required
def admin_requests(event_id):
    """View request queue for an event."""
    db = get_db()
    event = db.execute('SELECT * FROM events WHERE id = ?', (event_id,)).fetchone()
    if not event:
        abort(404)

    requests_list = db.execute(
        'SELECT * FROM requests WHERE event_id = ? ORDER BY created_at DESC',
        (event_id,)
    ).fetchall()
    return render_template(
        'admin/requests.html',
        event=event,
        requests=requests_list
    )


@app.route('/admin/requests/<int:request_id>/played', methods=['POST'])
@setup_required
@login_required
def mark_played(request_id):
    """Mark a request as played."""
    validate_csrf_token()
    db = get_db()
    req = db.execute('SELECT * FROM requests WHERE id = ?', (request_id,)).fetchone()
    if not req:
        abort(404)
    db.execute("UPDATE requests SET status = 'played' WHERE id = ?", (request_id,))
    db.commit()
    event_id = req['event_id']
    flash('Request marked as played!', 'success')
    return redirect(url_for('admin_requests', event_id=event_id))


@app.route('/admin/requests/<int:request_id>/dismiss', methods=['POST'])
@setup_required
@login_required
def dismiss_request(request_id):
    """Dismiss a request."""
    validate_csrf_token()
    db = get_db()
    req = db.execute('SELECT * FROM requests WHERE id = ?', (request_id,)).fetchone()
    if not req:
        abort(404)
    db.execute("UPDATE requests SET status = 'dismissed' WHERE id = ?", (request_id,))
    db.commit()
    event_id = req['event_id']
    flash('Request dismissed.', 'success')
    return redirect(url_for('admin_requests', event_id=event_id))


# --- Admin QR Code ---

@app.route('/admin/events/<int:event_id>/qr')
@setup_required
@login_required
def admin_qr(event_id):
    """Show QR code page for an event."""
    db = get_db()
    event = db.execute('SELECT * FROM events WHERE id = ?', (event_id,)).fetchone()
    if not event:
        abort(404)

    public_url = url_for('public_event', event_id=event_id, _external=True)
    return render_template('admin/qr.html', event=event, public_url=public_url)


@app.route('/admin/events/<int:event_id>/qr.png')
@setup_required
@login_required
def admin_qr_download(event_id):
    """Generate and download QR code PNG for an event."""
    db = get_db()
    event = db.execute('SELECT * FROM events WHERE id = ?', (event_id,)).fetchone()
    if not event:
        abort(404)

    public_url = url_for('public_event', event_id=event_id, _external=True)

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(public_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)

    return send_file(
        buf,
        mimetype='image/png',
        as_attachment=True,
        download_name=f'qr_event_{event_id}.png'
    )


# --- Public Routes ---

@app.route('/event/<int:event_id>')
def public_event(event_id):
    """Public event request page."""
    if not is_setup_complete():
        abort(404)

    db = get_db()
    event = db.execute('SELECT * FROM events WHERE id = ? AND active = 1', (event_id,)).fetchone()
    if not event:
        abort(404)

    providers = db.execute(
        'SELECT * FROM payment_providers WHERE enabled = 1 ORDER BY name'
    ).fetchall()

    dj_name = get_setting('dj_name', 'DJ')
    min_tip_amount = get_setting('min_tip_amount', '5.00')

    return render_template(
        'public/request.html',
        event=event,
        providers=providers,
        dj_name=dj_name,
        min_tip_amount=min_tip_amount
    )


@app.route('/event/<int:event_id>/request', methods=['POST'])
def public_submit_request(event_id):
    """Submit a song request."""
    if not is_setup_complete():
        abort(404)

    validate_csrf_token()

    db = get_db()
    event = db.execute('SELECT * FROM events WHERE id = ? AND active = 1', (event_id,)).fetchone()
    if not event:
        abort(404)

    # Apply length limits (Issue #5)
    song_title = request.form.get('song_title', '').strip()[:MAX_SONG_TITLE_LENGTH]
    artist = request.form.get('artist', '').strip()[:MAX_ARTIST_LENGTH]
    tip_amount = request.form.get('tip_amount', '0').strip()
    tip_confirmed = request.form.get('tip_confirmed')

    min_tip = float(get_setting('min_tip_amount', '5.00'))

    errors = []
    if not song_title:
        errors.append('Song title is required.')
    if not artist:
        errors.append('Artist name is required.')
    if not tip_confirmed:
        errors.append('You must confirm that you sent the tip.')

    try:
        tip_val = float(tip_amount)
        if tip_val < min_tip:
            errors.append(f'Minimum tip amount is ${min_tip:.2f}.')
    except ValueError:
        errors.append('Invalid tip amount.')
        tip_val = 0

    if errors:
        providers = db.execute(
            'SELECT * FROM payment_providers WHERE enabled = 1 ORDER BY name'
        ).fetchall()
        dj_name = get_setting('dj_name', 'DJ')
        min_tip_amount = get_setting('min_tip_amount', '5.00')
        for error in errors:
            flash(error, 'error')
        return render_template(
            'public/request.html',
            event=event,
            providers=providers,
            dj_name=dj_name,
            min_tip_amount=min_tip_amount,
            song_title=song_title,
            artist=artist,
            tip_amount=tip_amount
        )

    db.execute(
        'INSERT INTO requests (event_id, song_title, artist, tip_amount, status) VALUES (?, ?, ?, ?, ?)',
        (event_id, song_title, artist, tip_val, 'pending')
    )
    db.commit()

    dj_name = get_setting('dj_name', 'DJ')
    return render_template('public/success.html', event=event, dj_name=dj_name)


# --- Initialize DB on startup ---

with app.app_context():
    init_db()


if __name__ == '__main__':
    app.run(debug=True, port=5000)
