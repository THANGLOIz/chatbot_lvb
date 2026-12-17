'use client';
import { useState } from 'react';
import { login, ApiError } from '../lib/api';
import Icon from './Icons';
import { LangSwitch, ThemeSwitch } from './Controls';

const NET = (
  <svg className="net" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <polyline points="8,12 24,6 42,14 60,8 78,15 92,9" />
    <polyline points="8,12 14,30 6,52 10,74 30,86" />
    <polyline points="92,9 88,32 95,55 90,78 70,88" />
    <polyline points="78,15 88,32" />
    <polyline points="42,14 14,30" />
    <polyline points="60,8 88,32" />
    {[[8, 12], [24, 6], [42, 14], [60, 8], [78, 15], [92, 9], [14, 30], [88, 32], [6, 52], [95, 55], [10, 74], [30, 86], [70, 88], [90, 78]].map(([x, y]) => (
      <circle key={x + '-' + y} cx={x} cy={y} r=".35" />
    ))}
  </svg>
);

export default function LoginScreen({ t, lang, setLang, theme, setTheme, onLogin, notice }) {
  const [u, setU] = useState('');
  const [p, setP] = useState('');
  const [err, setErr] = useState(notice || '');
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    if (!u.trim() || !p) return setErr(t.err);
    setErr('');
    setBusy(true);
    try {
      onLogin(await login(u.trim(), p));
    } catch (ex) {
      setErr(ex instanceof ApiError ? (ex.status === 401 ? t.errLogin : ex.status === 0 ? t.errNet : ex.detail || t.errGeneric) : t.errGeneric);
      setBusy(false);
    }
  }

  return (
    <div className="login">
      <section className="hero">
        {NET}
        <div className="hb">
          <span className="logo" role="img" aria-label="LVB Bank" />
          <div>
            <b>{t.bn}</b>
            {t.sl ? <small className="sl">{t.sl}</small> : null}
          </div>
        </div>
        <div className="scene" role="img" aria-label="LVB Bank" />
        <div>
          <h1>{t.prod}</h1>
          <p>{t.tag2}</p>
        </div>
        <div className="flow">
          <span><b className="fi"><Icon name="doc" /></b><em>{t.f1}</em></span>
          <i />
          <span><b className="fi"><Icon name="search" /></b><em>{t.f2}</em></span>
          <i />
          <span><b className="fi"><Icon name="spark" /></b><em>{t.f3}</em></span>
        </div>
        <div className="lc">
          <b className="fi"><Icon name="lock" /></b>
          <span>{t.local}</span>
        </div>
      </section>
      <section className="form">
        <div className="tools">
          <LangSwitch lang={lang} setLang={setLang} />
          <ThemeSwitch theme={theme} setTheme={setTheme} t={t} />
        </div>
        <form onSubmit={submit} noValidate>
          <h2>{t.loginH}</h2>
          <label htmlFor="u">{t.user}</label>
          <input id="u" type="text" value={u} onChange={e => setU(e.target.value)} autoComplete="username" autoFocus />
          <label htmlFor="p">{t.pass}</label>
          <input id="p" type="password" value={p} onChange={e => setP(e.target.value)} autoComplete="current-password" />
          <p id="err" role="alert">{err}</p>
          <button className="pri" disabled={busy}>{t.signin}</button>
        </form>
      </section>
    </div>
  );
}
