'use client';
import { useEffect, useState } from 'react';
import LoginScreen from './LoginScreen';
import ChatApp from './ChatApp';
import { T } from '../lib/i18n';
import { getMe } from '../lib/api';
import { clearChats, clearSession, getSession, loadPrefs, savePrefs, setSession as storeSession } from '../lib/storage';

export default function App() {
  const [booted, setBooted] = useState(false);
  const [lang, setLang] = useState('vi');
  const [theme, setTheme] = useState('light');
  const [session, setSession] = useState(null);
  const [notice, setNotice] = useState('');
  const t = T[lang];

  // Khởi động: đọc tuỳ chọn + kiểm tra phiên cũ còn hiệu lực không
  useEffect(() => {
    const p = loadPrefs();
    setLang(p.lang && T[p.lang] ? p.lang : 'vi');
    setTheme(p.theme || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));
    const s = getSession();
    if (!s) {
      setBooted(true);
      return;
    }
    getMe(s.token)
      .then(me => {
        const full = { ...s, ...me };
        storeSession(full);
        setSession(full);
      })
      .catch(e => {
        if (e.status === 401) clearSession();
        else setSession(s); // backend tạm thời không trả lời: vẫn vào giao diện, lỗi sẽ hiện khi hỏi
      })
      .finally(() => setBooted(true));
  }, []);

  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dataset.theme = theme;
    if (booted) savePrefs({ lang, theme });
  }, [lang, theme, booted]);

  function login(res) {
    const s = { token: res.token, username: res.username, name: res.name, role: res.role, scopes: res.scopes || [] };
    storeSession(s);
    setNotice('');
    setSession(s);
  }

  function logout(msg = '') {
    if (session) clearChats(session.username); // máy dùng chung: không để lại lịch sử hỏi đáp
    clearSession();
    setNotice(msg);
    setSession(null);
  }

  if (!booted) return <div className="ldg"><span className="logo big" role="img" aria-label="LVB Bank" /></div>;
  return session ? (
    <ChatApp
      key={session.username} t={t} lang={lang} setLang={setLang} theme={theme} setTheme={setTheme}
      session={session} onLogout={() => logout()} onExpired={() => logout(t.expired)}
    />
  ) : (
    <LoginScreen t={t} lang={lang} setLang={setLang} theme={theme} setTheme={setTheme} onLogin={login} notice={notice} />
  );
}
