'use client';
import { useEffect, useRef } from 'react';
import { initials } from '../lib/util';

export default function ProfileDialog({ t, session, open, onClose, onLogout }) {
  const ref = useRef(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);

  const scopes = (session.scopes || []).map(s => t.scopes[s] || s).join(', ') || '—';
  const rows = [
    [t.pname, session.name],
    [t.puser, session.username],
    [t.prole, t.roles[session.role] || session.role],
    [t.pscope, scopes],
  ];
  return (
    <dialog ref={ref} onClose={onClose}>
      <div className="pfh">
        <span className="av">{initials(session.name, session.username)}</span>
        <div>
          <b>{session.name}</b>
          <br />
          <small>{t.roles[session.role] || session.role}</small>
        </div>
      </div>
      <dl className="pf">
        {rows.map(([k, v]) => (
          <div key={k} style={{ display: 'contents' }}>
            <dt>{k}</dt>
            <dd>{v}</dd>
          </div>
        ))}
      </dl>
      <div className="pfa">
        <button onClick={onClose}>{t.close}</button>
        <button className="pri" onClick={onLogout}>{t.logout}</button>
      </div>
    </dialog>
  );
}
