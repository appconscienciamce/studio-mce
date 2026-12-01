/* SINAPSIS · landing v4 — comportamiento compartido (corta y larga) */
const CONFIG = {
  precioEditor: 'USD 500',   // nivel 1
  linkPago: '',              // link de pago del nivel 1 (vacío = va al formulario)
  whatsapp: ''               // ej. '5491100000000' (vacío = no abre WhatsApp)
};
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;

$$('[data-precio]').forEach(el => el.textContent = CONFIG.precioEditor);
addEventListener('scroll', () => $('.barra').classList.toggle('fija', scrollY > 30), { passive: true });

/* botones: "Quiero mi editor" va al pago si existe; si no, al formulario con la opción marcada */
$$('[data-quiero]').forEach(a => a.addEventListener('click', ev => {
  if (a.dataset.quiero === 'editor' && CONFIG.linkPago) { ev.preventDefault(); location.href = CONFIG.linkPago; return; }
  const op = $(a.dataset.quiero === 'editor' ? '#op-editor' : '#op-llamada'); if (op) op.checked = true;
}));

/* ===== la sinapsis del hero: la señal sale del video y enciende cada rama ===== */
(() => {
  const red = $('.red'); if (!red) return;
  const svg = red.querySelector('svg'), centro = red.querySelector('.cel-centro'), cuentas = [...red.querySelectorAll('.cuenta')];
  const NS = 'http://www.w3.org/2000/svg';
  let pulsos = [];
  function dibujar() {
    svg.querySelectorAll('path').forEach(p => p.remove()); pulsos = [];
    if (getComputedStyle(svg).display === 'none') return;
    const r0 = red.getBoundingClientRect(), c = centro.getBoundingClientRect();
    const x0 = c.right - r0.left - 4, y0 = c.top - r0.top + c.height * .5;
    cuentas.forEach(k => {
      const b = k.getBoundingClientRect(), x1 = b.left - r0.left + 2, y1 = b.top - r0.top + b.height / 2;
      const d = `M${x0},${y0} C${x0 + (x1 - x0) * .55},${y0} ${x0 + (x1 - x0) * .45},${y1} ${x1},${y1}`;
      const base = document.createElementNS(NS, 'path'); base.setAttribute('d', d); svg.appendChild(base);
      const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); p.setAttribute('class', 'pulso'); svg.appendChild(p);
      pulsos.push(p);
    });
  }
  dibujar(); addEventListener('resize', dibujar);
  const espera = ms => new Promise(r => setTimeout(r, ms));
  async function ciclo() {
    while (true) {
      cuentas.forEach(k => k.classList.remove('viva'));
      await espera(1600);
      for (let i = 0; i < cuentas.length; i++) {
        const p = pulsos[i];
        if (p) { p.classList.remove('va'); void p.getBoundingClientRect(); p.classList.add('va'); }
        await espera(p ? 1050 : 400);
        cuentas[i].classList.add('viva');
        await espera(350);
      }
      await espera(4200);
    }
  }
  if (quieto) cuentas.forEach(k => k.classList.add('viva')); else ciclo();
})();

/* ===== el visor de formatos: tocás un formato y cambia el video ===== */
(() => {
  const visor = $('.visor'); if (!visor) return;
  const vid = visor.querySelector('video'), txt = visor.querySelector('.que-es');
  visor.querySelectorAll('.formatos button').forEach(b => b.addEventListener('click', () => {
    visor.querySelectorAll('.formatos button').forEach(x => x.setAttribute('aria-pressed', 'false'));
    b.setAttribute('aria-pressed', 'true');
    vid.poster = `muestras/${b.dataset.f}.jpg`; vid.src = `muestras/${b.dataset.f}.mp4`;
    vid.play().catch(() => {}); txt.textContent = b.dataset.d;
  }));
  const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? vid.play().catch(() => {}) : vid.pause()), { threshold: .3 });
  io.observe(vid);
})();

/* ===== formulario: se guarda en nuestro servidor ===== */
(() => {
  const f = $('#form'); if (!f) return;
  f.addEventListener('submit', async ev => {
    ev.preventDefault(); const b = f.querySelector('button[type=submit]'), err = $('.error-form');
    b.disabled = true; err.textContent = '';
    const d = Object.fromEntries(new FormData(f).entries()); d.perfil = document.body.dataset.version; d.utm = location.search;
    let ok = false;
    try { ok = (await fetch('/api/aplicar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(d) })).ok; } catch (e) {}
    if (!ok) { b.disabled = false; err.textContent = 'No se pudo enviar. Revisá tu conexión y probá de nuevo.'; return; }
    f.style.display = 'none'; $('.listo').style.display = 'block';
    if (d.nivel === 'Tu editor' && CONFIG.linkPago) setTimeout(() => location.href = CONFIG.linkPago, 1500);
    else if (CONFIG.whatsapp) setTimeout(() => location.href = `https://wa.me/${CONFIG.whatsapp}?text=` + encodeURIComponent(`Hola! Soy ${d.nombre} (${d.cuenta}). Me interesa: ${d.nivel}`), 1500);
  });
})();

/* ===== fondo: red neuronal lenta y tenue ===== */
(() => {
  const cv = $('#fondo'); if (!cv || quieto) return;
  const x = cv.getContext('2d'); let W, H, P = [];
  function tam() { W = cv.width = innerWidth * devicePixelRatio; H = cv.height = innerHeight * devicePixelRatio;
    P = Array.from({ length: Math.min(60, Math.round(innerWidth / 22)) }, () => ({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .18, vy: (Math.random() - .5) * .18 })); }
  tam(); addEventListener('resize', tam); const D = 140 * devicePixelRatio;
  (function cuadro() {
    x.clearRect(0, 0, W, H);
    for (const p of P) { p.x += p.vx; p.y += p.vy; if (p.x < 0 || p.x > W) p.vx *= -1; if (p.y < 0 || p.y > H) p.vy *= -1; }
    for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) {
      const a = P[i], b = P[j], d = Math.hypot(a.x - b.x, a.y - b.y);
      if (d < D) { x.strokeStyle = `rgba(217,164,65,${.14 * (1 - d / D)})`; x.lineWidth = devicePixelRatio; x.beginPath(); x.moveTo(a.x, a.y); x.lineTo(b.x, b.y); x.stroke(); }
    }
    for (const p of P) { x.fillStyle = 'rgba(240,200,115,.5)'; x.beginPath(); x.arc(p.x, p.y, 1.3 * devicePixelRatio, 0, 7); x.fill(); }
    requestAnimationFrame(cuadro);
  })();
})();
