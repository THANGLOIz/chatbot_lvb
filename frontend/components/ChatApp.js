'use client';
import { useEffect, useRef, useState } from 'react';
import Sidebar from './Sidebar';
import ChatView from './ChatView';
import ProfileDialog from './ProfileDialog';
import { streamChat, getHealth, sendFeedback } from '../lib/api';
import { loadChats, saveChats } from '../lib/storage';
import { uid, detectLang, copyText } from '../lib/util';

const newChat = () => ({ id: uid(), title: '', msgs: [] });

export default function ChatApp({ t, lang, setLang, theme, setTheme, session, onLogout, onExpired }) {
  const [chats, setChats] = useState([]);
  const [curId, setCurId] = useState(null);
  const [scopes, setScopes] = useState([]);
  const [sideOpen, setSideOpen] = useState(false);
  const [profile, setProfile] = useState(false);
  const [health, setHealth] = useState(null);
  const abortRef = useRef(null);

  // Nạp lịch sử của người dùng này
  useEffect(() => {
    const saved = loadChats(session.username);
    const first = saved.length ? saved : [newChat()];
    setChats(first);
    setCurId(first[0].id);
  }, [session.username]);

  // Lưu lịch sử (bỏ qua khi đang stream để khỏi ghi mỗi token)
  useEffect(() => {
    if (!chats.length || chats.some(c => c.msgs.some(m => m.busy))) return;
    saveChats(session.username, chats);
  }, [chats, session.username]);

  // Trạng thái backend / Ollama
  useEffect(() => {
    let alive = true;
    const check = () =>
      getHealth()
        .then(h => alive && setHealth(h.llm_up ? 'ok' : 'down'))
        .catch(() => alive && setHealth('net'));
    check();
    const id = setInterval(check, 30000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  const cur = chats.find(c => c.id === curId) || chats[0];
  const busy = !!cur && cur.msgs.some(m => m.busy);

  const patchMsg = (cid, mid, patch) =>
    setChats(cs =>
      cs.map(c =>
        c.id !== cid ? c : { ...c, msgs: c.msgs.map(m => (m.id !== mid ? m : { ...m, ...(typeof patch === 'function' ? patch(m) : patch) })) },
      ),
    );

  const errInfo = e =>
    e.status === 0 ? { text: t.errNet, detail: '' } : e.status === 503 ? { text: t.errLlm, detail: e.detail } : { text: t.errGeneric, detail: e.detail || '' };

  async function run(cid, mid, q, history) {
    const ctrl = new AbortController();
    abortRef.current = ctrl;
    try {
      await streamChat(
        session.token,
        { question: q, history, scopes, top_k: 3 },
        {
          signal: ctrl.signal,
          onToken: tok => patchMsg(cid, mid, m => ({ text: m.text + tok })),
          onSources: srcs => patchMsg(cid, mid, { srcs }),
          onError: msg => patchMsg(cid, mid, { err: { text: t.errLlm, detail: msg } }),
        },
      );
    } catch (e) {
      if (e.name === 'AbortError') {
        // người dùng bấm Dừng: giữ phần đã nhận
      } else if (e.status === 401) {
        onExpired();
        return;
      } else {
        patchMsg(cid, mid, { err: errInfo(e) });
      }
    } finally {
      patchMsg(cid, mid, { busy: false });
      if (abortRef.current === ctrl) abortRef.current = null;
    }
  }

  const toHistory = msgs =>
    msgs
      .filter(m => m.text && !m.err && !m.busy)
      .slice(-6)
      .map(m => ({ role: m.role === 'u' ? 'user' : 'assistant', content: m.text }));

  function send(text) {
    const q = text.trim();
    if (!q || busy || !cur) return;
    const um = { id: uid(), role: 'u', text: q };
    const am = { id: uid(), role: 'a', text: '', srcs: [], busy: true, q, fb: null, openSrc: null, err: null, lang: detectLang(q) };
    const history = toHistory(cur.msgs);
    setChats(cs => cs.map(c => (c.id !== cur.id ? c : { ...c, title: c.title || q.slice(0, 30), msgs: [...c.msgs, um, am] })));
    run(cur.id, am.id, q, history);
  }

  function regen(m) {
    if (busy || !cur) return;
    const i = cur.msgs.findIndex(x => x.id === m.id);
    const history = toHistory(cur.msgs.slice(0, Math.max(i - 1, 0)));
    patchMsg(cur.id, m.id, { text: '', srcs: [], busy: true, err: null, fb: null, openSrc: null, copied: false });
    run(cur.id, m.id, m.q, history);
  }

  function onAct(a, m) {
    if (a === 'regen') return regen(m);
    if (a === 'copy') {
      copyText(m.text);
      patchMsg(cur.id, m.id, { copied: true });
      setTimeout(() => patchMsg(cur.id, m.id, { copied: false }), 1500);
      return;
    }
    const next = m.fb === a ? null : a;
    patchMsg(cur.id, m.id, { fb: next });
    if (next) sendFeedback(session.token, { rating: next, question: m.q || '', answer: m.text, sources: (m.srcs || []).map(s => s.source) }).catch(() => {});
  }

  function onNew() {
    setSideOpen(false);
    if (cur && !cur.msgs.length) return;
    const c = newChat();
    setChats(cs => [c, ...cs]);
    setCurId(c.id);
  }

  function onDelete(id) {
    if (busy && (id === 'all' || id === curId)) abortRef.current?.abort();
    const rest = id === 'all' ? [] : chats.filter(c => c.id !== id);
    const next = rest.length ? rest : [newChat()];
    setChats(next);
    if (!next.some(c => c.id === curId)) setCurId(next[0].id);
  }

  // const scopeKeys = session.scopes || [];
  const scopeKeys = (session.scopes && session.scopes.length) ? 
  session.scopes : ['public', 'hr', 'internal', 'customers'];

  const onToggleScope = (key) => {
  setScopes((prev) =>
    prev.includes(key) ? prev.filter((item) => item !== key) : [...prev, key]
  );
  };
  return (
    <div className="app">
      <Sidebar
        t={t} lang={lang} setLang={setLang} theme={theme} setTheme={setTheme} session={session}
        chats={chats} curId={cur ? cur.id : null} open={sideOpen}
        onSelect={id => { setCurId(id); setSideOpen(false); }}
        onNew={onNew} onDelete={onDelete} onProfile={() => setProfile(true)} onLogout={onLogout}
      />
      <ChatView
        t={t} lang={lang} chat={cur} busy={busy} health={health}
        scopes={scopes} setScopes={setScopes} scopeKeys={scopeKeys} onToggleScope={onToggleScope}
        onSend={send} onStop={() => abortRef.current?.abort()}
        onToggleSrc={(mid, sid) => cur && patchMsg(cur.id, mid, m => ({ openSrc: m.openSrc === sid ? null : sid }))}
        onAct={onAct} onMenu={() => setSideOpen(o => !o)}
      />
      <ProfileDialog t={t} session={session} open={profile} onClose={() => setProfile(false)} onLogout={() => { setProfile(false); onLogout(); }} />
    </div>
  );
}
