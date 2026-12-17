// Phiên đăng nhập + lịch sử chat lưu bằng sessionStorage (mất khi đóng tab) — an toàn hơn cho máy dùng chung.
// Muốn lưu lâu dài: đổi sessionStorage -> localStorage ở 2 hàm dưới, hoặc làm lịch sử phía server (bước sau).
const safe = (fn, fallback) => {
  try {
    return fn();
  } catch {
    return fallback;
  }
};
const ss = () => window.sessionStorage;

export const getSession = () => safe(() => JSON.parse(ss().getItem('lvb.session') || 'null'), null);
export const setSession = s => safe(() => ss().setItem('lvb.session', JSON.stringify(s)));
export const clearSession = () => safe(() => ss().removeItem('lvb.session'));

export const loadChats = user => safe(() => JSON.parse(ss().getItem('lvb.chats.' + user) || '[]'), []);
export const saveChats = (user, chats) =>
  safe(() => {
    const clean = chats.slice(0, 50).map(c => ({ ...c, msgs: c.msgs.map(m => (m.busy ? { ...m, busy: false } : m)) }));
    ss().setItem('lvb.chats.' + user, JSON.stringify(clean));
  });
export const clearChats = user => safe(() => ss().removeItem('lvb.chats.' + user));

// Tuỳ chọn giao diện (không nhạy cảm) lưu lâu dài
export const loadPrefs = () => safe(() => JSON.parse(localStorage.getItem('lvb.prefs') || '{}'), {});
export const savePrefs = p => safe(() => localStorage.setItem('lvb.prefs', JSON.stringify(p)));
