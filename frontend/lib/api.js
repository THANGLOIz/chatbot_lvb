export const API = (process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8010').replace(/\/$/, '');

export class ApiError extends Error {
  constructor(status, detail) {
    super(detail || `HTTP ${status}`);
    this.status = status; // 0 = không kết nối được
    this.detail = detail || '';
  }
}

async function readDetail(res) {
  try {
    const j = await res.json();
    return typeof j.detail === 'string' ? j.detail : JSON.stringify(j.detail);
  } catch {
    return '';
  }
}

async function request(path, { method = 'GET', token, body, signal } = {}) {
  let res;
  try {
    res = await fetch(API + path, {
      method,
      signal,
      headers: { ...(body ? { 'Content-Type': 'application/json' } : {}), ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch (e) {
    if (e.name === 'AbortError') throw e;
    throw new ApiError(0, String(e.message || e));
  }
  if (!res.ok) throw new ApiError(res.status, await readDetail(res));
  return res.json();
}

export const login = (username, password) => request('/auth/login', { method: 'POST', body: { username, password } });
export const getMe = token => request('/auth/me', { token });
export const getHealth = () => request('/health');
export const sendFeedback = (token, payload) => request('/feedback', { method: 'POST', token, body: payload });

/** Gọi /chat/stream (SSE qua fetch). Sự kiện: token | sources | error | done. */
export async function streamChat(token, payload, { onToken, onSources, onError, signal }) {
  let res;
  try {
    res = await fetch(API + '/chat/stream', {
      method: 'POST',
      signal,
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    });
  } catch (e) {
    if (e.name === 'AbortError') throw e;
    throw new ApiError(0, String(e.message || e));
  }
  if (!res.ok) throw new ApiError(res.status, await readDetail(res));

  const reader = res.body.getReader();
  const dec = new TextDecoder('utf-8');
  let buf = '';
  const handle = block => {
    for (const line of block.split('\n')) {
      if (!line.startsWith('data:')) continue;
      let ev;
      try {
        ev = JSON.parse(line.slice(5).trim());
      } catch {
        continue;
      }
      if (ev.type === 'token') onToken?.(ev.text);
      else if (ev.type === 'sources') onSources?.(ev.sources);
      else if (ev.type === 'error') onError?.(ev.message);
    }
  };
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += dec.decode(value, { stream: true });
    let i;
    while ((i = buf.indexOf('\n\n')) >= 0) {
      handle(buf.slice(0, i));
      buf = buf.slice(i + 2);
    }
  }
  if (buf.trim()) handle(buf);
}
