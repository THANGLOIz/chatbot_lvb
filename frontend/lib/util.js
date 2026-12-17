export const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 8);

export const detectLang = q =>
  /[\u0e80-\u0eff]/.test(q)
    ? 'lo'
    : /[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]/i.test(q)
      ? 'vi'
      : 'en';

export const initials = (name, fallback = '?') => {
  const parts = (name || '').trim().split(/\s+/).filter(Boolean);
  const s = parts.slice(-2).map(w => Array.from(w)[0]).join('').toUpperCase();
  return s || (fallback || '?').slice(0, 2).toUpperCase();
};

// navigator.clipboard chỉ có trên https/localhost; mạng nội bộ http://IP cần phương án dự phòng
export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try {
      ok = document.execCommand('copy');
    } catch {}
    ta.remove();
    return ok;
  }
}
