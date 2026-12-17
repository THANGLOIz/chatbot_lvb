import Icon from './Icons';

export const LANGS = [
  ['vi', 'VI'],
  ['lo', 'ລາວ'],
  ['en', 'EN'],
];

export function LangSwitch({ lang, setLang }) {
  return (
    <div className="langs" role="group" aria-label="Language">
      {LANGS.map(([k, label]) => (
        <button key={k} type="button" aria-pressed={lang === k} onClick={() => setLang(k)}>
          {label}
        </button>
      ))}
    </div>
  );
}

export function ThemeSwitch({ theme, setTheme, t }) {
  return (
    <div className="langs" role="group" aria-label="Theme">
      {[['light', 'sun'], ['dark', 'moon']].map(([k, ic]) => (
        <button key={k} type="button" className="ib" aria-pressed={theme === k} title={t[k]} aria-label={t[k]} onClick={() => setTheme(k)}>
          <Icon name={ic} />
        </button>
      ))}
    </div>
  );
}
