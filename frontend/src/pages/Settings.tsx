import { useState, useEffect } from 'react';
import { getSettings, updateSettings, verifyPassword } from '../api';
import type { DJSettingsData } from '../api';

export default function Settings() {
  const [authenticated, setAuthenticated] = useState(false);
  const [password, setPassword] = useState('');
  const [authError, setAuthError] = useState('');
  const [settings, setSettings] = useState<DJSettingsData>({
    venmo_username: '',
    min_tip_amount: 5,
    dj_name: 'DJ',
    message_to_fans: '',
  });
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const saved = sessionStorage.getItem('dj_password');
    if (saved) {
      verifyPassword(saved).then((valid) => {
        if (valid) {
          setAuthenticated(true);
          loadSettings();
        } else {
          sessionStorage.removeItem('dj_password');
        }
      });
    }
  }, []);

  const loadSettings = async () => {
    try {
      const s = await getSettings();
      setSettings(s);
    } catch {
      setError('Failed to load settings');
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError('');
    const valid = await verifyPassword(password);
    if (valid) {
      sessionStorage.setItem('dj_password', password);
      setAuthenticated(true);
      loadSettings();
    } else {
      setAuthError('Invalid password');
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSaved(false);
    try {
      const pw = sessionStorage.getItem('dj_password') || '';
      const updated = await updateSettings(settings, pw);
      setSettings(updated);
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save settings');
    }
  };

  if (!authenticated) {
    return (
      <div className="page settings-page">
        <div className="card">
          <h2>DJ Settings</h2>
          <p>Enter your password to access settings.</p>
          {authError && <p className="error">{authError}</p>}
          <form onSubmit={handleLogin}>
            <div className="form-group">
              <label htmlFor="settings-password">Password</label>
              <input
                id="settings-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="DJ Password"
                required
              />
            </div>
            <button type="submit" className="btn btn-primary btn-full">
              Login
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="page settings-page">
      <div className="card">
        <h2>DJ Settings</h2>
        {error && <p className="error">{error}</p>}
        {saved && <p className="success">Settings saved!</p>}
        <form onSubmit={handleSave}>
          <div className="form-group">
            <label htmlFor="djName">DJ Name</label>
            <input
              id="djName"
              type="text"
              value={settings.dj_name}
              onChange={(e) => setSettings({ ...settings, dj_name: e.target.value })}
              placeholder="Your DJ name"
            />
          </div>
          <div className="form-group">
            <label htmlFor="venmoUsername">Venmo Username</label>
            <input
              id="venmoUsername"
              type="text"
              value={settings.venmo_username}
              onChange={(e) => setSettings({ ...settings, venmo_username: e.target.value })}
              placeholder="your-venmo-handle"
            />
          </div>
          <div className="form-group">
            <label htmlFor="minTip">Minimum Tip Amount ($)</label>
            <input
              id="minTip"
              type="number"
              value={settings.min_tip_amount}
              onChange={(e) => setSettings({ ...settings, min_tip_amount: parseFloat(e.target.value) || 0 })}
              min="0"
              step="0.5"
            />
          </div>
          <div className="form-group">
            <label htmlFor="message">Message to Fans</label>
            <textarea
              id="message"
              value={settings.message_to_fans}
              onChange={(e) => setSettings({ ...settings, message_to_fans: e.target.value })}
              placeholder="A message shown on the request page"
              rows={3}
            />
          </div>
          <button type="submit" className="btn btn-primary btn-full">
            Save Settings
          </button>
        </form>
      </div>
    </div>
  );
}
