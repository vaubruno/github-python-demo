import { useState, useEffect, useCallback } from 'react';
import { getRequests, updateRequestStatus, verifyPassword } from '../api';
import type { SongRequestResponse } from '../api';

export default function Dashboard() {
  const [password, setPassword] = useState('');
  const [authenticated, setAuthenticated] = useState(false);
  const [requests, setRequests] = useState<SongRequestResponse[]>([]);
  const [filter, setFilter] = useState<'pending' | 'played' | 'dismissed'>('pending');
  const [error, setError] = useState('');
  const [authError, setAuthError] = useState('');

  const storedPassword = () => sessionStorage.getItem('dj_password') || '';

  useEffect(() => {
    const saved = sessionStorage.getItem('dj_password');
    if (saved) {
      verifyPassword(saved).then((valid) => {
        if (valid) setAuthenticated(true);
        else sessionStorage.removeItem('dj_password');
      });
    }
  }, []);

  const fetchRequests = useCallback(async () => {
    try {
      const data = await getRequests(filter);
      setRequests(data);
    } catch {
      setError('Failed to load requests');
    }
  }, [filter]);

  useEffect(() => {
    if (authenticated) {
      fetchRequests();
    }
  }, [authenticated, fetchRequests]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError('');
    const valid = await verifyPassword(password);
    if (valid) {
      sessionStorage.setItem('dj_password', password);
      setAuthenticated(true);
    } else {
      setAuthError('Invalid password');
    }
  };

  const handleStatusUpdate = async (id: number, status: string) => {
    try {
      await updateRequestStatus(id, status, storedPassword());
      fetchRequests();
    } catch {
      setError('Failed to update request');
    }
  };

  const totalTips = requests
    .filter((r) => r.status === 'played' || filter === 'played')
    .reduce((sum, r) => sum + r.tip_amount, 0);

  if (!authenticated) {
    return (
      <div className="page dashboard-page">
        <div className="card">
          <h2>DJ Dashboard</h2>
          <p>Enter your password to access the dashboard.</p>
          {authError && <p className="error">{authError}</p>}
          <form onSubmit={handleLogin}>
            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                id="password"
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
    <div className="page dashboard-page">
      <div className="dashboard-header">
        <h2>Song Requests</h2>
        {filter === 'played' && (
          <div className="tips-summary">
            Total Tips: <strong>${totalTips.toFixed(2)}</strong>
          </div>
        )}
      </div>

      <div className="filter-tabs">
        <button
          className={`tab ${filter === 'pending' ? 'active' : ''}`}
          onClick={() => setFilter('pending')}
        >
          Pending
        </button>
        <button
          className={`tab ${filter === 'played' ? 'active' : ''}`}
          onClick={() => setFilter('played')}
        >
          Played
        </button>
        <button
          className={`tab ${filter === 'dismissed' ? 'active' : ''}`}
          onClick={() => setFilter('dismissed')}
        >
          Dismissed
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      <div className="requests-list">
        {requests.length === 0 ? (
          <p className="empty-message">No {filter} requests</p>
        ) : (
          requests.map((req) => (
            <div key={req.id} className="request-card">
              <div className="request-info">
                <div className="request-song">
                  <strong>{req.artist}</strong> - {req.song_name}
                </div>
                <div className="request-meta">
                  <span className="tip-amount">${req.tip_amount.toFixed(2)}</span>
                  {req.requester_name && (
                    <span className="requester">from {req.requester_name}</span>
                  )}
                  <span className="time">
                    {new Date(req.created_at).toLocaleTimeString()}
                  </span>
                </div>
              </div>
              {filter === 'pending' && (
                <div className="request-actions">
                  <button
                    className="btn btn-success btn-sm"
                    onClick={() => handleStatusUpdate(req.id, 'played')}
                  >
                    Play
                  </button>
                  <button
                    className="btn btn-danger btn-sm"
                    onClick={() => handleStatusUpdate(req.id, 'dismissed')}
                  >
                    Dismiss
                  </button>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
