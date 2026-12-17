'use client';
import { useState } from 'react';
import Icon from './Icons';
import { LangSwitch, ThemeSwitch } from './Controls';
import { initials } from '../lib/util';

export default function Sidebar({ t, lang, setLang, theme, setTheme, session, chats, curId, open, onSelect, onNew, onDelete, onProfile, onLogout }) {
  const [filter, setFilter] = useState('');
  const [cf, setCf] = useState(null); // id đang chờ xác nhận xoá, hoặc 'all'
  const list = chats.filter(c => c.title && c.title.toLowerCase().includes(filter.toLowerCase()));

  const confirmRow = (id, q) => (
    <div className="hr cf">
      <span>{q}</span>
      <button onClick={() => { onDelete(id); setCf(null); }}>{t.del}</button>
      <button onClick={() => setCf(null)}>{t.cancel}</button>
    </div>
  );

  return (
    <aside className={'side' + (open ? ' open' : '')}>
      <div className="brandrow">
        <span className="logo" role="img" aria-label="LVB Bank" />
        <div>
          <b>LVB Bank</b>
          <small>{t.ai}</small>
        </div>
      </div>
      <button className="pri" onClick={onNew}>+ <span>{t.newChat}</span></button>
      <input type="search" value={filter} onChange={e => setFilter(e.target.value)} placeholder={t.search} aria-label={t.search} />
      <div className="hist">
        {list.length > 0 &&
          (cf === 'all' ? (
            confirmRow('all', t.delallq)
          ) : (
            <div className="hh">
              <small>{t.today}</small>
              <button className="ib" title={t.delall} aria-label={t.delall} onClick={() => setCf('all')}><Icon name="trash" /></button>
            </div>
          ))}
        {list.map(c =>
          cf === c.id ? (
            <div key={c.id}>{confirmRow(c.id, t.delq)}</div>
          ) : (
            <div className="hr" key={c.id}>
              <button className={c.id === curId ? 'on' : ''} onClick={() => onSelect(c.id)}>{c.title}</button>
              <button className="ib" title={t.del} aria-label={t.del} onClick={() => setCf(c.id)}><Icon name="trash" /></button>
            </div>
          ),
        )}
      </div>
      <div className="foot">
        <div className="frow">
          <LangSwitch lang={lang} setLang={setLang} />
          <ThemeSwitch theme={theme} setTheme={setTheme} t={t} />
        </div>
        <div className="user">
          <button className="ub" title={t.profile} aria-label={t.profile} onClick={onProfile}>
            <span className="av">{initials(session.name, session.username)}</span>
            <span>
              <b>{session.name}</b>
              <small>{t.roles[session.role] || session.role}</small>
            </span>
          </button>
          <button className="ib" title={t.logout} aria-label={t.logout} onClick={onLogout}><Icon name="out" /></button>
        </div>
      </div>
    </aside>
  );
}
