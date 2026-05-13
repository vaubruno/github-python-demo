from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class SongRequest(db.Model):
    __tablename__ = 'song_requests'

    id = db.Column(db.Integer, primary_key=True)
    artist = db.Column(db.String(200), nullable=False)
    song_name = db.Column(db.String(200), nullable=False)
    tip_amount = db.Column(db.Float, nullable=False)
    requester_name = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'artist': self.artist,
            'song_name': self.song_name,
            'tip_amount': self.tip_amount,
            'requester_name': self.requester_name,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class DJSettings(db.Model):
    __tablename__ = 'dj_settings'

    id = db.Column(db.Integer, primary_key=True)
    venmo_username = db.Column(db.String(100), nullable=True)
    min_tip_amount = db.Column(db.Float, default=5.0)
    dj_name = db.Column(db.String(100), default='DJ')
    message_to_fans = db.Column(db.String(500), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'venmo_username': self.venmo_username,
            'min_tip_amount': self.min_tip_amount,
            'dj_name': self.dj_name,
            'message_to_fans': self.message_to_fans
        }
