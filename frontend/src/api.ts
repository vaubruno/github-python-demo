const BASE_URL = '/api';

export interface SongRequestData {
  artist: string;
  song_name: string;
  tip_amount: number;
  requester_name?: string;
}

export interface SongRequestResponse {
  id: number;
  artist: string;
  song_name: string;
  tip_amount: number;
  requester_name: string | null;
  status: string;
  created_at: string;
}

export interface DJSettingsData {
  venmo_username: string;
  min_tip_amount: number;
  dj_name: string;
  message_to_fans: string;
}

export async function submitRequest(data: SongRequestData): Promise<SongRequestResponse> {
  const res = await fetch(`${BASE_URL}/requests`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.error || 'Failed to submit request');
  }
  return res.json();
}

export async function getRequests(status?: string): Promise<SongRequestResponse[]> {
  const url = status ? `${BASE_URL}/requests?status=${status}` : `${BASE_URL}/requests`;
  const res = await fetch(url);
  if (!res.ok) throw new Error('Failed to fetch requests');
  return res.json();
}

export async function updateRequestStatus(
  id: number,
  status: string,
  password: string
): Promise<SongRequestResponse> {
  const res = await fetch(`${BASE_URL}/requests/${id}`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
      'X-DJ-Password': password,
    },
    body: JSON.stringify({ status }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.error || 'Failed to update request');
  }
  return res.json();
}

export async function getSettings(): Promise<DJSettingsData> {
  const res = await fetch(`${BASE_URL}/settings`);
  if (!res.ok) throw new Error('Failed to fetch settings');
  return res.json();
}

export async function updateSettings(
  data: Partial<DJSettingsData>,
  password: string
): Promise<DJSettingsData> {
  const res = await fetch(`${BASE_URL}/settings`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'X-DJ-Password': password,
    },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.error || 'Failed to update settings');
  }
  return res.json();
}

export async function verifyPassword(password: string): Promise<boolean> {
  const res = await fetch(`${BASE_URL}/auth/verify`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ password }),
  });
  const data = await res.json();
  return data.success === true;
}
