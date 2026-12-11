/* Logo SINAPSIS: cerebro de dos hemisferios con sinapsis que cruzan el medio. */
window.logoSinapsis = function (tam, brillo) {
  const L = 'M48 14C38 8 24 10 18 20C10 22 6 32 9 40C4 46 5 58 11 63C10 73 18 82 28 82C33 89 44 90 48 85Z';
  const surcosL = ['M40 20C32 22 30 30 36 34', 'M20 29C27 33 27 41 18 46', 'M28 48C37 45 42 53 36 60', 'M15 61C24 60 28 68 22 75', 'M42 67C35 71 37 79 44 81'];
  const g = (d, m) => `<path d="${d}" ${m ? 'transform="translate(100 0) scale(-1 1)"' : ''}/>`;
  const id = 'lg' + Math.random().toString(36).slice(2, 7);
  const nodos = [[36, 34], [64, 40], [36, 60], [64, 54], [28, 48], [72, 30]];
  return `<svg viewBox="0 0 100 100" width="${tam}" height="${tam}" aria-label="Sinapsis">
    <defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#EDE4FF"/><stop offset=".5" stop-color="#B18CFF"/><stop offset="1" stop-color="#5B3FB8"/></linearGradient>
    <filter id="${id}b"><feGaussianBlur stdDeviation="2.2"/></filter></defs>
    ${brillo ? `<g filter="url(#${id}b)" opacity=".55" fill="none" stroke="#B18CFF" stroke-width="3">${g(L)}${g(L, 1)}</g>` : ''}
    <g fill="rgba(177,140,255,.06)" stroke="url(#${id})" stroke-width="2.4" stroke-linejoin="round">${g(L)}${g(L, 1)}</g>
    <g fill="none" stroke="url(#${id})" stroke-width="1.8" stroke-linecap="round" opacity=".85">${surcosL.map(d => g(d)).join('')}${surcosL.map(d => g(d, 1)).join('')}</g>
    <g stroke="#D9C8FF" stroke-width="1" opacity=".9" fill="none"><path d="M36 34L64 40M36 60L64 54M28 48L64 40M72 30L64 54" stroke-dasharray="2 2.2"/></g>
    ${nodos.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="2.6" fill="#FFF1CC"/><circle cx="${x}" cy="${y}" r="5" fill="#D9C8FF" opacity=".25"/>`).join('')}
  </svg>`;
};
