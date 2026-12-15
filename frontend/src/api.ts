export interface Requirement {
  id: string;
  description: string;
  confirmed: boolean;
}

export interface JobProfile {
  id: string;
  title: string;
  requirements: Requirement[];
  status: 'draft' | 'confirmed';
  version: number;
}

let csrfToken = '';
const base = '/api/v1';

export async function connect(): Promise<string> {
  const response = await fetch(`${base}/session`, {
    headers: { 'X-Screenly-Client': '1' }, credentials: 'same-origin', cache: 'no-store',
  });
  if (!response.ok) throw new Error('Die lokale Sitzung konnte nicht gestartet werden.');
  const session: { csrf_token: string; role: string } = await response.json();
  csrfToken = session.csrf_token;
  return session.role;
}

export async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const response = await fetch(`${base}${path}`, {
    method,
    credentials: 'same-origin',
    headers: method === 'GET' ? {} : { 'Content-Type': body instanceof File ? 'application/pdf' : 'application/json', 'X-Screenly-CSRF': csrfToken },
    ...(method === 'GET' || method === 'DELETE' ? {} : { body: body instanceof File ? body : JSON.stringify(body === undefined ? {} : body) }),
  });
  if (!response.ok) {
    if (response.status === 401) throw new Error('Lokale Sitzung abgelaufen. Bitte lade die Seite neu.');
    const data = await response.json().catch(() => null);
    throw new Error(data?.error?.message ?? 'Der Vorgang konnte nicht abgeschlossen werden.');
  }
  return response.json();
}

export const api = {
  list: () => request<JobProfile[]>('/job-profiles'),
  create: (title: string, requirements: string[]) => request<JobProfile>('/job-profiles', 'POST', { title, requirements }),
  rename: (id: string, title: string) => request<JobProfile>(`/job-profiles/${id}`, 'PATCH', { title }),
  editRequirement: (profile: string, id: string, description: string) => request<JobProfile>(`/job-profiles/${profile}/requirements/${id}`, 'PATCH', { description }),
  confirmRequirement: (profile: string, id: string) => request<JobProfile>(`/job-profiles/${profile}/requirements/${id}/confirm`, 'POST'),
  confirm: (id: string) => request<JobProfile>(`/job-profiles/${id}/confirm`, 'POST'),
};
