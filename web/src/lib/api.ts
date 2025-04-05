/** API client for communicating with the backend services */

const API_BASE = '/api/v1';
const AI_BASE = 'http://localhost:3002/api/v1';

interface ApiResponse<T> {
  data?: T;
  error?: string;
}

async function request<T>(url: string, options?: RequestInit): Promise<ApiResponse<T>> {
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers
      }
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ message: 'Unknown error' }));
      return { error: error.message || `HTTP ${response.status}` };
    }

    const data = await response.json();
    return { data };
  } catch (err) {
    return { error: err instanceof Error ? err.message : 'Network error' };
  }
}

// Workspace API
export const workspaces = {
  list: () => request<any[]>(`${API_BASE}/workspaces`),
  get: (id: string) => request<any>(`${API_BASE}/workspaces/${id}`),
  create: (data: { name: string; description?: string }) =>
    request<any>(`${API_BASE}/workspaces`, {
      method: 'POST',
      body: JSON.stringify(data)
    })
};

// Document API
export const documents = {
  list: () => request<any[]>(`${API_BASE}/documents`),
  get: (id: string) => request<any>(`${API_BASE}/documents/${id}`),
  create: (data: { workspace_id: string; title: string; content_type?: string }) =>
    request<any>(`${API_BASE}/documents`, {
      method: 'POST',
      body: JSON.stringify(data)
    })
};

// AI API
export const ai = {
  chat: (messages: { role: string; content: string }[], options?: { model?: string }) =>
    request<any>(`${AI_BASE}/chat/completions`, {
      method: 'POST',
      body: JSON.stringify({ messages, ...options })
    }),
  embed: (text: string | string[]) =>
    request<any>(`${AI_BASE}/embeddings`, {
      method: 'POST',
      body: JSON.stringify({ text })
    }),
  search: (query: string, workspace_id: string, limit = 10) =>
    request<any>(`${AI_BASE}/search`, {
      method: 'POST',
      body: JSON.stringify({ query, workspace_id, limit })
    })
};
