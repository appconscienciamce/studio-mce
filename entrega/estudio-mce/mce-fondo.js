/* STUDIO MCE · cabecera de "códigos" como la de la plataforma de Consciencia MCE (2026-12-12):
   una cuadrícula de puntitos que se prenden y se apagan en azul, con un brillo azul al centro.
   Liviana: un canvas arriba del contenido, ~24 cuadros por segundo, se frena con la pestaña oculta
   y queda quieta si la compu pide menos movimiento. Solo va en Studio MCE (lo copia aplicar_tema.py). */
(function () {
  const main = document.querySelector('main');
  if (!main) return;
  const cv = document.createElement('canvas');
  cv.className = 'mceCodigos';
  cv.setAttribute('aria-hidden', 'true');
  main.prepend(cv);
  const x = cv.getContext('2d');
  const PASO = 13, ALTO = 210, quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let W = 0, H = ALTO, cols = 0, filas = 0, luz = [], vel = [], dpr = 1;

  function medir() {
    dpr = Math.min(2, window.devicePixelRatio || 1);
    W = main.clientWidth; H = ALTO;
    cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
    x.setTransform(dpr, 0, 0, dpr, 0, 0);
    cols = Math.ceil(W / PASO) + 1; filas = Math.ceil(H / PASO) + 1;
    luz = new Float32Array(cols * filas); vel = new Float32Array(cols * filas);
    for (let i = 0; i < luz.length; i++) if (Math.random() < .12) { luz[i] = Math.random(); vel[i] = -(.004 + Math.random() * .012); }
  }

  function cuadro() {
    x.clearRect(0, 0, W, H);
    // brillo azul al centro-derecha
    const g = x.createRadialGradient(W * .62, H * .45, 0, W * .62, H * .45, W * .38);
    g.addColorStop(0, 'rgba(0,61,199,.22)'); g.addColorStop(1, 'rgba(0,61,199,0)');
    x.fillStyle = g; x.fillRect(0, 0, W, H);
    for (let f = 0; f < filas; f++) {
      for (let c = 0; c < cols; c++) {
        const i = f * cols + c;
        if (!quieto) {
          if (vel[i] === 0 && Math.random() < .0016) vel[i] = .03 + Math.random() * .05;   // se prende
          if (vel[i] !== 0) {
            luz[i] += vel[i];
            if (luz[i] >= 1) { luz[i] = 1; vel[i] = -(.006 + Math.random() * .014); }          // y se apaga despacio
            else if (luz[i] <= 0) { luz[i] = 0; vel[i] = 0; }
          }
        }
        const l = luz[i], px = c * PASO + 6, py = f * PASO + 6;
        if (l > .02) {
          x.fillStyle = `rgba(77,131,255,${(.18 + l * .82).toFixed(3)})`;
          x.beginPath(); x.arc(px, py, 1.1 + l * .7, 0, 6.283); x.fill();
        } else {
          x.fillStyle = 'rgba(120,150,220,.16)';
          x.fillRect(px - .8, py - .8, 1.6, 1.6);
        }
      }
    }
  }

  let ultimo = 0, id = 0;
  function bucle(t) {
    id = requestAnimationFrame(bucle);
    if (t - ultimo < 42) return;     // ~24 cuadros por segundo alcanzan
    ultimo = t; cuadro();
  }
  medir(); cuadro();
  if (!quieto) id = requestAnimationFrame(bucle);
  // la app arranca oculta (pantalla de la llave): se vuelve a medir cuando aparece o cambia de tamaño
  new ResizeObserver(() => { if (main.clientWidth !== W) { medir(); cuadro(); } }).observe(main);
  document.addEventListener('visibilitychange', () => {
    if (quieto) return;
    if (document.hidden) cancelAnimationFrame(id); else id = requestAnimationFrame(bucle);
  });
})();
