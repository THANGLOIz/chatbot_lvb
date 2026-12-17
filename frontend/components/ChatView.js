'use client';
import { useEffect, useRef, useState } from 'react';
import Icon from './Icons';
import { Q } from '../lib/i18n';

function withCites(text, n, onCite) {
  return text.split(/(\[\d+\])/g).map((part, i) => {
    const m = part.match(/^\[(\d+)\]$/);
    if (m && +m[1] >= 1 && +m[1] <= n) {
      return (
        <button key={i} type="button" className="cite" onClick={() => onCite(+m[1])}>
          {part}
        </button>
      );
    }
    return part;
  });
}

function Answer({ m, t, onToggleSrc, onAct }) {
  if (m.busy && !m.text && !m.err) {
    return (
      <div className="a" lang={m.lang}>
        <p className="mut">{t.searching}</p>
      </div>
    );
  }
  const srcs = (m.srcs || []).slice(0, 3);
  const open = srcs.find(s => s.id === m.openSrc);
  const act = (a, Ic) => (
    <button key={a} className={'ib' + (m.fb === a ? ' on' : '')} title={t[a]} aria-label={t[a]} onClick={() => onAct(a, m)}>
      <Icon name={Ic} />
    </button>
  );
  return (
    <div className="a" lang={m.lang}>
      {srcs.length > 0 && (
        <small className="rs">
          <Icon name="search" />
          {t.rs(srcs.length)}
        </small>
      )}
      <div className="srcs">
        {srcs.map(s => (
          <button key={s.id} className={'src' + (m.openSrc === s.id ? ' on' : '')} onClick={() => onToggleSrc(m.id, s.id)}>
            <b>{s.id} · {s.source}</b>
            <small>{[s.location || s.title, (s.via || []).map(v => t.via[v] || v).join(' + ')].filter(Boolean).join(' · ')}</small>
          </button>
        ))}
      </div>
      {open && (
        <blockquote className="pas">
          <small>{t.pas} · {open.source}</small>
          <br />
          {open.location ? `${open.location}: ` : ''}
          {open.snippet}
        </blockquote>
      )}
      {m.text ? <p>{withCites(m.text, srcs.length, id => onToggleSrc(m.id, id))}</p> : null}
      {m.err && (
        <div className="merr" role="alert">
          {m.err.text}
          {m.err.detail ? <small>{m.err.detail}</small> : null}
        </div>
      )}
      {!m.busy && m.text && (
        <div className="acts">
          {act('copy', m.copied ? 'check' : 'copy')}
          {act('up', 'up')}
          {act('down', 'down')}
          {act('regen', 'redo')}
        </div>
      )}
      {!m.busy && !m.text && m.err && <div className="acts">{act('regen', 'redo')}</div>}
    </div>
  );
}

export default function ChatView({ t, lang, chat, busy, health, scopes, setScopes, scopeKeys, onSend, onStop, onToggleSrc, onAct, onMenu, onToggleScope }) {
  const [input, setInput] = useState('');
  const box = useRef(null);
  const msgs = chat ? chat.msgs : [];

  useEffect(() => {
    if (box.current) box.current.scrollTop = box.current.scrollHeight;
  }, [msgs, chat && chat.id]);

  function submit() {
    if (busy || !input.trim()) return;
    onSend(input);
    setInput('');
  }

  const status = health === 'ok' ? null : health === 'down' ? t.statusDown : health === 'net' ? t.statusNet : null;

  return (
    <main>
      <header>
        <button className="menu" onClick={onMenu}>{t.menu}</button>
        <h2>{t.title}</h2>
        <span className="badge">{t.rag}</span>
        <span className="badge">{t.local}</span>
        {health === 'ok' && <span className="badge soft">{t.statusOk}</span>}
        {status && <span className="badge warn">{status}</span>}
      </header>
      <div className="msgs" ref={box}>
        {msgs.length ? (
          <div className="in">
            {msgs.map(m =>
              m.role === 'u' ? (
                <div className="u" key={m.id}>{m.text}</div>
              ) : (
                <Answer key={m.id} m={m} t={t} onToggleSrc={onToggleSrc} onAct={onAct} />
              ),
            )}
          </div>
        ) : (
          <div className="empty">
            <span className="logo big" role="img" aria-label="LVB Bank" />
            <p className="mut">{t.empty}</p>
          </div>
        )}
      </div>
      <div className="comp">
        {scopeKeys.length > 0 && (
          <div className="scope">
            <span>{t.scope}</span>
            <select value={scopes} onChange={e => setScopes(e.target.value)}>
              <option value="all">{t.all}</option>
                {scopeKeys.map(k => (
                  <option key={k} value={k}>
                    {t.scopes?.[k] || k}
                  </option>
                ))}
            </select>
            {/* <button 
              type="button"
              onClick={() => setScopes([])}
              className={scopes.length === 0 ? "active" : ""}
            >
              {t.all}
            </button> */}

            {/* {scopeKeys.map((k) => {
              const isSelected = scopes.includes(k);
              return (
                <button
                  key = {k}
                  type= "button"
                  onClick={() => onToggleScope(k)}
                  className={isSelected ? "active" : ""}
                >
                  {isSelected ? "✓" : ""}
                  {t.scopes?.[k] || k}
                </button>
              );
            })} */}

            {/* <select value={scope} onChange={e => setScope(e.target.value)}>
              <option value="all">{t.all}</option>
              {scopeKeys.map(k => (
                <option key={k} value={k}>{t.scopes[k] || k}</option>
              ))}
            </select> */}
          </div>
        )}
        <div className="sug">
          {Q[lang].map(q => (
            <button key={q} disabled={busy} onClick={() => onSend(q)}>{q}</button>
          ))}
        </div>
        <div className="box">
          <textarea
            rows={2}
            value={input}
            placeholder={t.ph}
            aria-label={t.ph}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => {
              // Không gửi khi đang gõ dấu tiếng Việt (Telex/VNI) hoặc bộ gõ Lào
              if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing && e.keyCode !== 229) {
                e.preventDefault();
                submit();
              }
            }}
          />
          {busy ? (
            <button className="pri stop" onClick={onStop} title={t.stop} aria-label={t.stop}><Icon name="stop" /></button>
          ) : (
            <button className="pri" onClick={submit} title={t.send} aria-label={t.send}>↑</button>
          )}
        </div>
        <small>{t.hint}</small>
      </div>
    </main>
  );
}
