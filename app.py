import hmac
import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from models import db, SongRequest, DJSettings

DJ_PASSWORD = os.environ.get('DJ_PASSWORD', 'djadmin')

basedir = os.path.abspath(os.path.dirname(__file__))


def create_app(config=None):
    """Application factory for Flask app."""
    application = Flask(__name__, static_folder='frontend/dist', static_url_path='')
    CORS(application)

    instance_path = os.path.join(basedir, 'instance')
    os.makedirs(instance_path, exist_ok=True)

    application.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(
        instance_path, 'djrequests.db'
    )
    application.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    if config:
        application.config.update(config)

    db.init_app(application)

    with application.app_context():
        db.create_all()
        # Ensure default DJ settings exist
        if not DJSettings.query.first():
            default_settings = DJSettings(
                venmo_username='',
                min_tip_amount=5.0,
                dj_name='DJ',
                message_to_fans=''
            )
            db.session.add(default_settings)
            db.session.commit()

    register_routes(application)
    return application


def require_dj_password(f):
    """Decorator to require DJ password in X-DJ-Password header."""
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        password = request.headers.get('X-DJ-Password', '')
        if not hmac.compare_digest(password, DJ_PASSWORD):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated


def register_routes(application):
    """Register all API routes on the application."""

    @application.route('/api/requests', methods=['POST'])
    def create_request():
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Request body is required'}), 400

        artist = data.get('artist')
        song_name = data.get('song_name')
        tip_amount = data.get('tip_amount')

        if not artist or not song_name or tip_amount is None:
            return jsonify({'error': 'artist, song_name, and tip_amount are required'}), 400

        try:
            tip_amount_float = float(tip_amount)
        except (TypeError, ValueError):
            return jsonify({'error': 'tip_amount must be a number'}), 400

        if tip_amount_float <= 0:
            return jsonify({'error': 'tip_amount must be greater than 0'}), 400

        if len(artist) > 200:
            return jsonify({'error': 'artist must be 200 characters or less'}), 400
        if len(song_name) > 200:
            return jsonify({'error': 'song_name must be 200 characters or less'}), 400
        requester_name = data.get('requester_name')
        if requester_name and len(requester_name) > 100:
            return jsonify({'error': 'requester_name must be 100 characters or less'}), 400

        song_request = SongRequest(
            artist=artist,
            song_name=song_name,
            tip_amount=tip_amount_float,
            requester_name=requester_name
        )
        db.session.add(song_request)
        db.session.commit()

        return jsonify(song_request.to_dict()), 201

    @application.route('/api/requests', methods=['GET'])
    def list_requests():
        status = request.args.get('status')
        if status:
            requests_list = SongRequest.query.filter_by(status=status).order_by(
                SongRequest.created_at.desc()
            ).all()
        else:
            requests_list = SongRequest.query.order_by(
                SongRequest.created_at.desc()
            ).all()

        return jsonify([r.to_dict() for r in requests_list])

    @application.route('/api/requests/<int:request_id>', methods=['PATCH'])
    @require_dj_password
    def update_request(request_id):
        song_request = db.session.get(SongRequest, request_id)
        if not song_request:
            return jsonify({'error': 'Request not found'}), 404

        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({'error': 'status is required'}), 400

        new_status = data['status']
        if new_status not in ('pending', 'played', 'dismissed'):
            return jsonify({'error': 'Invalid status. Must be pending, played, or dismissed'}), 400

        song_request.status = new_status
        db.session.commit()

        return jsonify(song_request.to_dict())

    @application.route('/api/settings', methods=['GET'])
    def get_settings():
        settings = DJSettings.query.first()
        if not settings:
            settings = DJSettings(
                venmo_username='',
                min_tip_amount=5.0,
                dj_name='DJ',
                message_to_fans=''
            )
            db.session.add(settings)
            db.session.commit()

        return jsonify(settings.to_dict())

    @application.route('/api/settings', methods=['PUT'])
    @require_dj_password
    def update_settings():
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Request body is required'}), 400

        settings = DJSettings.query.first()
        if not settings:
            settings = DJSettings()
            db.session.add(settings)

        if 'venmo_username' in data:
            settings.venmo_username = data['venmo_username']
        if 'min_tip_amount' in data:
            settings.min_tip_amount = float(data['min_tip_amount'])
        if 'dj_name' in data:
            settings.dj_name = data['dj_name']
        if 'message_to_fans' in data:
            settings.message_to_fans = data['message_to_fans']

        db.session.commit()

        return jsonify(settings.to_dict())

    @application.route('/api/auth/verify', methods=['POST'])
    def verify_password():
        data = request.get_json()
        if not data or 'password' not in data:
            return jsonify({'error': 'password is required'}), 400

        if hmac.compare_digest(data['password'], DJ_PASSWORD):
            return jsonify({'success': True})
        else:
            return jsonify({'success': False}), 401

    @application.route('/', defaults={'path': ''})
    @application.route('/<path:path>')
    def serve_frontend(path):
        """Serve the React SPA. Falls back to index.html for client-side routing."""
        dist_dir = os.path.join(application.root_path, 'frontend', 'dist')

        if not os.path.exists(dist_dir):
            return jsonify({
                'message': 'Frontend not built yet. Run: cd frontend && npm install && npm run build'
            }), 200

        # Try to serve the requested file
        file_path = os.path.join(dist_dir, path)
        if path and os.path.isfile(file_path):
            return send_from_directory(dist_dir, path)

        # Fall back to index.html for SPA routing
        index_path = os.path.join(dist_dir, 'index.html')
        if os.path.isfile(index_path):
            return send_from_directory(dist_dir, 'index.html')

        return jsonify({
            'message': 'Frontend not built yet. Run: cd frontend && npm install && npm run build'
        }), 200


app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
