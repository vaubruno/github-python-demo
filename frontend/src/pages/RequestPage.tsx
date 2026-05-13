import { useState, useEffect } from 'react';
import { getSettings, submitRequest } from '../api';
import type { DJSettingsData } from '../api';

export default function RequestPage() {
  const [settings, setSettings] = useState<DJSettingsData | null>(null);
  const [artist, setArtist] = useState('');
  const [songName, setSongName] = useState('');
  const [tipAmount, setTipAmount] = useState('');
  const [requesterName, setRequesterName] = useState('');
  const [step, setStep] = useState<'form' | 'confirm' | 'done'>('form');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getSettings()
      .then((s) => {
        setSettings(s);
        setTipAmount(String(s.min_tip_amount));
      })
      .catch(() => setError('Failed to load DJ settings'))
      .finally(() => setLoading(false));
  }, []);

  const venmoNote = `Song Request: ${artist} - ${songName}`;

  const venmoDeepLink = settings
    ? `venmo://paycharge?txn=pay&recipients=${encodeURIComponent(settings.venmo_username)}&amount=${encodeURIComponent(tipAmount)}&note=${encodeURIComponent(venmoNote)}`
    : '';

  const venmoWebLink = settings
    ? `https://venmo.com/${encodeURIComponent(settings.venmo_username)}?txn=pay&amount=${encodeURIComponent(tipAmount)}&note=${encodeURIComponent(venmoNote)}`
    : '';

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!artist.trim() || !songName.trim()) {
      setError('Artist and song name are required');
      return;
    }

    const tip = parseFloat(tipAmount);
    if (isNaN(tip) || (settings && tip < settings.min_tip_amount)) {
      setError(`Minimum tip is $${settings?.min_tip_amount ?? 5}`);
      return;
    }

    // Open Venmo deep link
    window.location.href = venmoDeepLink;

    // Show confirmation step
    setTimeout(() => setStep('confirm'), 500);
  };

  const handleConfirm = async () => {
    setError('');
    try {
      await submitRequest({
        artist: artist.trim(),
        song_name: songName.trim(),
        tip_amount: parseFloat(tipAmount),
        requester_name: requesterName.trim() || undefined,
      });
      setStep('done');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit request');
    }
  };

  if (loading) {
    return <div className="page loading">Loading...</div>;
  }

  if (step === 'done') {
    return (
      <div className="page request-page">
        <div className="card success-card">
          <h2>Request Submitted!</h2>
          <p>Your song request has been sent to {settings?.dj_name || 'the DJ'}.</p>
          <button className="btn btn-primary" onClick={() => { setStep('form'); setArtist(''); setSongName(''); setRequesterName(''); }}>
            Request Another Song
          </button>
        </div>
      </div>
    );
  }

  if (step === 'confirm') {
    return (
      <div className="page request-page">
        <div className="card confirm-card">
          <h2>Confirm Payment</h2>
          <p>Did you complete the Venmo payment of <strong>${tipAmount}</strong>?</p>
          <div className="confirm-actions">
            <button className="btn btn-primary" onClick={handleConfirm}>
              Yes, I Paid!
            </button>
            <button className="btn btn-secondary" onClick={() => setStep('form')}>
              Go Back
            </button>
          </div>
          <div className="venmo-fallback">
            <p>Venmo didn't open? Use this link:</p>
            <a href={venmoWebLink} target="_blank" rel="noopener noreferrer" className="btn btn-link">
              Open Venmo Web
            </a>
          </div>
          {error && <p className="error">{error}</p>}
        </div>
      </div>
    );
  }

  return (
    <div className="page request-page">
      <div className="card">
        <h2>{settings?.dj_name ? `${settings.dj_name}'s` : ''} Song Requests</h2>
        {settings?.message_to_fans && (
          <p className="dj-message">{settings.message_to_fans}</p>
        )}
        {error && <p className="error">{error}</p>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="requesterName">Your Name (optional)</label>
            <input
              id="requesterName"
              type="text"
              value={requesterName}
              onChange={(e) => setRequesterName(e.target.value)}
              placeholder="Your name"
            />
          </div>
          <div className="form-group">
            <label htmlFor="artist">Artist *</label>
            <input
              id="artist"
              type="text"
              value={artist}
              onChange={(e) => setArtist(e.target.value)}
              placeholder="Artist name"
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="songName">Song Name *</label>
            <input
              id="songName"
              type="text"
              value={songName}
              onChange={(e) => setSongName(e.target.value)}
              placeholder="Song title"
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="tipAmount">
              Tip Amount (min ${settings?.min_tip_amount ?? 5})
            </label>
            <input
              id="tipAmount"
              type="number"
              value={tipAmount}
              onChange={(e) => setTipAmount(e.target.value)}
              min={settings?.min_tip_amount ?? 5}
              step="0.01"
              required
            />
          </div>
          <button type="submit" className="btn btn-primary btn-full">
            Send Tip & Request Song
          </button>
        </form>
      </div>
    </div>
  );
}
