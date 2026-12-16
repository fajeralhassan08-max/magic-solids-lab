/* عناصر واجهة مشتركة: الروبوت لمّاح، البلورات، أدوات DOM */
export function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const k in attrs) {
    if (k === 'class') e.className = attrs[k];
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), attrs[k]);
    else if (k === 'html') e.innerHTML = attrs[k];
    else e.setAttribute(k, attrs[k]);
  }
  kids.flat().forEach((c) => c != null && e.append(c instanceof Node ? c : document.createTextNode(c)));
  return e;
}

export function robotSVG(mood = 'happy') {
  const eyes = mood === 'think'
    ? '<rect x="38" y="44" width="12" height="5" rx="2.5" fill="#A8DDD5"/><rect x="70" y="44" width="12" height="5" rx="2.5" fill="#A8DDD5"/>'
    : '<ellipse cx="44" cy="45" rx="6.5" ry="8" fill="#A8DDD5"/><ellipse cx="76" cy="45" rx="6.5" ry="8" fill="#A8DDD5"/>';
  const mouth = mood === 'think' ? '<path d="M52 60 h16" stroke="#A8DDD5" stroke-width="4" stroke-linecap="round"/>'
    : '<path d="M50 57 q10 9 20 0" stroke="#A8DDD5" stroke-width="4" fill="none" stroke-linecap="round"/>';
  const span = document.createElement('span');
  span.innerHTML = `<svg viewBox="0 0 120 150" xmlns="http://www.w3.org/2000/svg" aria-label="الروبوت لمّاح">
  <ellipse cx="60" cy="144" rx="30" ry="5" fill="#51416F" opacity=".12"/>
  <line x1="60" y1="18" x2="60" y2="6" stroke="#51416F" stroke-width="3"/>
  <path d="M60 -2 l7 8 -7 8 -7 -8z" fill="#A8DDD5" stroke="#3FB3A0" stroke-width="1.5"/>
  <rect x="14" y="18" width="92" height="62" rx="26" fill="#C9B8F0"/>
  <rect x="7" y="38" width="10" height="22" rx="5" fill="#9875DC"/><rect x="103" y="38" width="10" height="22" rx="5" fill="#9875DC"/>
  <rect x="26" y="29" width="68" height="40" rx="17" fill="#51416F"/>${eyes}${mouth}
  <rect x="53" y="80" width="14" height="8" fill="#C9B8F0"/>
  <rect x="26" y="86" width="68" height="52" rx="20" fill="#FAF8F3" stroke="#E3DBF8" stroke-width="2"/>
  <rect x="42" y="98" width="36" height="24" rx="7" fill="#C5DDF5"/>
  <path d="M60 103 l8 4 v8 l-8 4 -8 -4 v-8z" fill="#9875DC"/>
  <rect x="12" y="92" width="12" height="32" rx="6" fill="#9875DC"/><rect x="96" y="92" width="12" height="32" rx="6" fill="#9875DC"/>
</svg>`;
  return span.firstElementChild;
}

export function crystalSVG(lit = false, size = 44) {
  const s = document.createElement('span');
  const f = lit ? '#EBC66B' : '#D9D3E8', f2 = lit ? '#F6DE9C' : '#ECE8F4', st = lit ? '#C9A243' : '#B8AECD';
  s.innerHTML = `<svg viewBox="0 0 40 56" width="${size}" height="${size * 1.4}" xmlns="http://www.w3.org/2000/svg">
  ${lit ? '<ellipse cx="20" cy="28" rx="19" ry="26" fill="#EBC66B" opacity=".25"/>' : ''}
  <path d="M20 2 L36 20 L20 54 L4 20 Z" fill="${f}" stroke="${st}" stroke-width="2" stroke-linejoin="round"/>
  <path d="M20 2 L26 20 L20 54 L14 20 Z" fill="${f2}"/><path d="M4 20 H36" stroke="${st}" stroke-width="1.5"/></svg>`;
  return s.firstElementChild;
}

export function lammahSays(text, kind = '', mood = 'happy') {
  return h('div', { class: 'lammah fade-in' }, robotSVG(mood), h('div', { class: 'bubble ' + kind }, text));
}

export function fmtTime(sec) {
  const AR = '٠١٢٣٤٥٦٧٨٩'; const m = Math.floor(sec / 60), s = Math.round(sec % 60);
  return '\u2066' + `${m}:${String(s).padStart(2, '0')}`.replace(/[0-9]/g, (d) => AR[d]) + '\u2069';
}
