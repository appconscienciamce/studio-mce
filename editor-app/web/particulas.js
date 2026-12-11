/* SINAPSIS · partículas 3D (cerebro en la entrada; adentro, una figura por sección — 2026-12-03) (el mismo de la landing v5, destellos iridiscentes). 2026-12-02.
   Fondo vivo: en la pantalla de entrada ocupa el lado del arte (reemplaza al logo quieto);
   adentro queda a la derecha, tenue, detrás del contenido. Gira solo y se aparta del mouse. */
(() => {
  if (!window.THREE) return;
  const movil = innerWidth < 820, R = Math.random;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches && movil) return;
  const N = movil ? 5000 : 11000;
  const gdir = () => { let x, y, z, d; do { x = R() * 2 - 1; y = R() * 2 - 1; z = R() * 2 - 1; d = x * x + y * y + z * z; } while (d > 1 || d < 1e-4); d = Math.sqrt(d); return [x / d, y / d, z / d]; };
  const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  function cerebro(n) {
    const o = new Float32Array(n * 3); let i = 0;
    while (i < n) {
      const r = R(); let x, y, z;
      if (r < .76) {
        const u = gdir(); x = u[0] * 1.42; y = u[1] * 1.0; z = u[2] * 1.1;
        if (x > .3) y *= 1 + (x - .3) * .08;
        if (y < -.22) { if (R() < .45) continue; y = -.22 + (y + .22) * .5; }
        if (y < 0 && x > -.2 && x < .9) y -= .18 * Math.sin((x + .2) / 1.1 * Math.PI) * ss(0, -.2, y);
        const az = Math.abs(z); if (az < .14 && y > 0) { const k = (.14 - az) / .14; y -= k * .22 * y; }
        const wx = x + .32 * Math.sin(y * 4.1 + z * 3.3), wy = y + .32 * Math.sin(z * 4.7 + x * 3.9), wz = z + .32 * Math.sin(x * 4.3 + y * 3.1);
        const v = Math.sin(wx * 6.2) + Math.sin(wy * 6.2) + Math.sin(wz * 6.2), a = Math.min(1, Math.abs(v) / 1.1);
        if (R() > .1 + .9 * a) continue;
        const k = (1 + .045 * a) * (1 - Math.pow(R(), 4) * .2); x *= k; y *= k; z *= k;
      } else if (r < .89) {
        const u = gdir(); x = -.92 + u[0] * .48; y = -.52 + u[1] * .27; z = u[2] * .66;
        if (Math.abs(Math.sin(y * 52 + x * 8)) < .35) continue;
      } else if (r < .94) {
        const t = R(), a = R() * 6.283, rr = .13 * (1 - .25 * t) * Math.sqrt(R());
        x = -.32 + t * .12 + Math.cos(a) * rr; y = -.42 - t * .78; z = Math.sin(a) * rr;
      } else {
        const u = gdir(), k = Math.cbrt(R()) * .82; x = u[0] * 1.3 * k; y = u[1] * .8 * k; z = u[2] * 1.0 * k;
      }
      o[i * 3] = x; o[i * 3 + 1] = y + .16; o[i * 3 + 2] = z; i++;
    }
    return o;
  }

  /* --- 1: fragmentos dispersos --- */
  function dispersos(n) {
    const o = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { o[i * 3] = (R() * 2 - 1) * 7.5; o[i * 3 + 1] = (R() * 2 - 1) * 4.2; o[i * 3 + 2] = -5 + R() * 6.5; }
    return o;
  }
  /* --- 2: botón play dentro de un aro --- */
  function play(n) {
    const o = new Float32Array(n * 3);
    const A = [-.5, .68], B = [-.5, -.68], C = [.72, 0];
    for (let i = 0; i < n; i++) {
      let x, y, z; const r = R();
      if (r < .5) { const a = R() * 6.283, rr = 1.45 + (R() - .5) * .09; x = Math.cos(a) * rr; y = Math.sin(a) * rr; z = (R() - .5) * .14; }
      else if (r < .58) { const a = R() * 6.283, rr = 1.68 + (R() - .5) * .03; x = Math.cos(a) * rr; y = Math.sin(a) * rr; z = (R() - .5) * .05; }
      else {
        let u = R(), v = R(); if (u + v > 1) { u = 1 - u; v = 1 - v; }
        if (r < .7) { const e = Math.floor(R() * 3), t = R(), P = [A, B, C], p = P[e], q = P[(e + 1) % 3]; u = 0; x = p[0] + (q[0] - p[0]) * t; y = p[1] + (q[1] - p[1]) * t; }
        else { x = A[0] + (B[0] - A[0]) * u + (C[0] - A[0]) * v; y = A[1] + (B[1] - A[1]) * u + (C[1] - A[1]) * v; }
        z = (R() - .5) * .3;
      }
      o[i * 3] = x; o[i * 3 + 1] = y; o[i * 3 + 2] = z;
    }
    return o;
  }
  /* --- 3: planeta con anillos y lunas (cuentas) --- */
  function orbita(n) {
    const o = new Float32Array(n * 3);
    const rot = (p, ax, ay) => { let [x, y, z] = p; let c = Math.cos(ax), s = Math.sin(ax); [y, z] = [y * c - z * s, y * s + z * c]; c = Math.cos(ay); s = Math.sin(ay); [x, z] = [x * c + z * s, -x * s + z * c]; return [x, y, z]; };
    const lunas = [0, 2.1, 4.2];
    for (let i = 0; i < n; i++) {
      const r = R(); let p;
      if (r < .38) { const u = gdir(), k = .72 * (1 - Math.pow(R(), 5) * .25); p = [u[0] * k, u[1] * k, u[2] * k]; }
      else if (r < .7) { const a = R() * 6.283, rr = 1.15 + R() * .42; p = rot([Math.cos(a) * rr, (R() - .5) * .03, Math.sin(a) * rr], .38, 0); }
      else if (r < .86) { const a = R() * 6.283, rr = 1.95 + (R() - .5) * .04; p = rot([Math.cos(a) * rr, 0, Math.sin(a) * rr], -.55, .5); }
      else { const m = lunas[Math.floor(R() * 3)], u = gdir(), k = .13; const c = rot([Math.cos(m) * 1.95, 0, Math.sin(m) * 1.95], -.55, .5); p = [c[0] + u[0] * k, c[1] + u[1] * k, c[2] + u[2] * k]; }
      o[i * 3] = p[0]; o[i * 3 + 1] = p[1]; o[i * 3 + 2] = p[2];
    }
    return o;
  }
  /* --- 4: lamparita (ideas) --- */
  function lampara(n) {
    const o = new Float32Array(n * 3);
    const rad = y => {
      if (y > -.2) return Math.sqrt(Math.max(0, 1 - (y - .35) * (y - .35)));
      if (y > -.92) { const t = (y + .2) / -.72; return .835 + (.43 - .835) * ss(0, 1, t); }
      if (y > -1.38) return .43 + .03 * Math.sin(y * 42);
      return .43 * (1 - (-1.38 - y) / .16);
    };
    for (let i = 0; i < n; i++) {
      let x, y, z;
      if (R() < .07) { // filamento
        const t = R(); y = -.55 + t * .85; x = Math.sin(t * 28) * .16; z = Math.cos(t * 28) * .05;
        if (t < .25) { x *= .3; }
      } else {
        let rr; do { y = -1.54 + R() * 2.89; rr = rad(y); } while (R() > rr / 1.0);
        const a = R() * 6.283, j = 1 - Math.pow(R(), 6) * .12; x = Math.cos(a) * rr * j; z = Math.sin(a) * rr * j;
      }
      o[i * 3] = x * 1.05; o[i * 3 + 1] = y * 1.05 + .12; o[i * 3 + 2] = z * 1.05;
    }
    return o;
  }
  /* --- 5: escalera de 4 anillos que asciende --- */
  function escalera(n) {
    const o = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const r = R(); let x, y, z;
      if (r < .72) { const k = Math.floor(R() * 3), a = R() * 6.283, rr = (2.3 - k * .55) + (R() - .5) * .07; x = Math.cos(a) * rr; z = Math.sin(a) * rr; y = -1.35 + k * 1.35 + (R() - .5) * .04; }
      else if (r < .92) { const t = R(), a = t * 6.283 * 2.2, rr = 2.3 - t * 1.26; x = Math.cos(a) * rr; z = Math.sin(a) * rr; y = -1.35 + t * 2.7; }
      else { const u = gdir(), k = .2 * Math.cbrt(R()); x = u[0] * k; y = 1.95 + u[1] * k; z = u[2] * k; }
      o[i * 3] = x; o[i * 3 + 1] = y; o[i * 3 + 2] = z;
    }
    return o;
  }
  /* --- 7: ventana de navegador con una landing adentro --- */
  function navegador(n) {
    const o = new Float32Array(n * 3), W = 1.6, H = 1.1;
    for (let i = 0; i < n; i++) {
      const r = R(); let x, y, z = (R() - .5) * .08;
      if (r < .3) {                                         // marco
        const per = R() * 2 * (W + H) * 2; let s = per;
        if (s < 2 * W) { x = -W + s; y = H; } else if ((s -= 2 * W) < 2 * H) { x = W; y = H - s; } else if ((s -= 2 * H) < 2 * W) { x = W - s; y = -H; } else { s -= 2 * W; x = -W; y = -H + s; }
        x += (R() - .5) * .04; y += (R() - .5) * .04;
      } else if (r < .37) { x = -W + R() * 2 * W; y = H - .26 + (R() - .5) * .02; }            // barra superior
      else if (r < .41) { const k = Math.floor(R() * 3), a = R() * 6.283, rr = .045 * Math.sqrt(R()); x = -W + .17 + k * .14 + Math.cos(a) * rr; y = H - .13 + Math.sin(a) * rr; }
      else if (r < .64) {                                   // renglones del título y texto
        const L = [[.55, .2, 1.25], [.3, .2, 1.0], [.0, .07, 1.1], [-.14, .07, .9]][Math.floor(R() * 4)];
        x = -W + .22 + R() * L[2]; y = L[0] + (R() - .5) * L[1];
      } else if (r < .72) {                                 // botón
        const a = R(); x = -W + .22 + a * .62; y = -.45 + (R() - .5) * .16;
      } else {                                              // la figura de luz a la derecha
        const u = gdir(), k = .5 * (1 - Math.pow(R(), 4) * .2); x = .75 + u[0] * k; y = -.05 + u[1] * k; z = u[2] * k;
      }
      o[i * 3] = x; o[i * 3 + 1] = y; o[i * 3 + 2] = z;
    }
    return o;
  }
  /* --- 8: dos anillos enlazados (acompañamiento) --- */
  function enlace(n) {
    const o = new Float32Array(n * 3), Rr = 1.0, rt = .13;
    for (let i = 0; i < n; i++) {
      const a = R() * 6.283, b = R() * 6.283, k = rt * (1 - Math.pow(R(), 3) * .3);
      const cx = (Rr + k * Math.cos(b)) * Math.cos(a), cy = (Rr + k * Math.cos(b)) * Math.sin(a), cz = k * Math.sin(b);
      let x, y, z;
      if (R() < .5) { x = cx - .55; y = cy; z = cz; } else { x = cx + .55; y = cz; z = cy; }
      const c1 = Math.cos(.75), s1 = Math.sin(.75), c2 = Math.cos(.45), s2 = Math.sin(.45);   // inclinado para que se vean los dos aros
      [x, z] = [x * c1 + z * s1, -x * s1 + z * c1]; [y, z] = [y * c2 - z * s2, y * s2 + z * c2];
      o[i * 3] = x; o[i * 3 + 1] = y; o[i * 3 + 2] = z;
    }
    return o;
  }
  /* el mismo índice termina en un lugar parecido de forma a forma: ordenamos por altura para que la transición fluya */
  const ordenar = arr => {
    const idx = [...Array(N).keys()].sort((a, b) => (arr[a * 3 + 1] + arr[a * 3] * .15) - (arr[b * 3 + 1] + arr[b * 3] * .15));
    const o = new Float32Array(N * 3); idx.forEach((j, k) => { o[k * 3] = arr[j * 3]; o[k * 3 + 1] = arr[j * 3 + 1]; o[k * 3 + 2] = arr[j * 3 + 2]; }); return o;
  };

  // FORMAS app · cada sección de la plataforma con su figura (la entrada siempre el cerebro)
  const FN = [n => cerebro(n), null, play, orbita, lampara, escalera, null, navegador, enlace], FC = {};
  const forma = i => FC[i] || (FC[i] = ordenar(FN[i](N)));
  const FK = [1, 1, .62, .7, .74, .5, 1, .74, .8];
  const RUTA = { inicio: 0, perfil: 0, ajustes: 0, admin: 0, estudio: 2, curso: 2, orbita: 3, carta: 3, adn: 4, mesa: 4, asistente: 4,
    camino: 5, insignias: 5, resultados: 5, biblioteca: 7, anuncios: 7, espia: 7, mentoria: 8, growth: 8 };
  const cv = document.createElement('canvas'); cv.id = 'cerebro3d';
  cv.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none;transition:opacity 1.2s ease;opacity:0';
  document.body.insertBefore(cv, document.body.firstChild);
  let ren;
  try { ren = new THREE.WebGLRenderer({ canvas: cv, antialias: false, alpha: true, powerPreference: 'low-power' }); } catch (e) { cv.remove(); return; }
  const DPR = Math.min(devicePixelRatio || 1, movil ? 1.5 : 1.6);
  ren.setPixelRatio(DPR); ren.setClearColor(0x000000, 0);
  const esc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, 1, .1, 60); cam.position.set(0, 0, 6.2);
  const grupo = new THREE.Group(); esc.add(grupo);

  const geo = new THREE.BufferGeometry(), aRnd = new Float32Array(N * 4);
  for (let i = 0; i < N; i++) { const k = R(); aRnd[i * 4] = R(); aRnd[i * 4 + 1] = R(); aRnd[i * 4 + 2] = k < .58 ? .2 : k < .86 ? .7 : .95; aRnd[i * 4 + 3] = R(); }
  const aDir = new Float32Array(N * 3); for (let i = 0; i < N; i++) { const u = gdir(); aDir[i * 3] = u[0]; aDir[i * 3 + 1] = u[1]; aDir[i * 3 + 2] = u[2]; }
  geo.setAttribute('position', new THREE.BufferAttribute(forma(0).slice(), 3));
  geo.setAttribute('aTo', new THREE.BufferAttribute(forma(0).slice(), 3));
  geo.setAttribute('aDir', new THREE.BufferAttribute(aDir, 3));
  geo.setAttribute('aRnd', new THREE.BufferAttribute(aRnd, 4));
  const U = { uT: { value: 1 }, uTime: { value: 0 }, uSize: { value: movil ? .04 : .042 }, uScale: { value: 1 }, uOpac: { value: 1 }, uMouse: { value: new THREE.Vector3(99, 99, 0) } };
  const mat = new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `
      attribute vec4 aRnd; attribute vec3 aTo,aDir; uniform float uT,uTime,uSize,uScale; uniform vec3 uMouse;
      varying vec3 vCol; varying float vAng,vKind,vTw;
      vec3 pal(float h){ vec3 c0=vec3(1.0,.80,.32), c1=vec3(1.0,.93,.62), c2=vec3(1.0,.38,.66), c3=vec3(.56,.40,1.0), c4=vec3(.30,.86,.80);
        h=fract(h)*5.0; if(h<1.0) return mix(c0,c1,h); if(h<2.0) return mix(c1,c2,h-1.0); if(h<3.0) return mix(c2,c3,h-2.0); if(h<4.0) return mix(c3,c4,h-3.0); return mix(c4,c0,h-4.0); }
      void main(){
        float e = smoothstep(0.0,1.0,clamp(uT*1.15-aRnd.w*.15,0.0,1.0));
        vec3 b = mix(position, aTo, e) + aDir * .55 * sin(3.14159*e);
        vec3 p = b + normalize(b+1e-4) * .02 * sin(uTime*.9 + aRnd.w*6.283);
        vec4 w = modelMatrix * vec4(p,1.0);
        vec3 dm = w.xyz - uMouse; float dl = length(dm.xy);
        w.xyz += normalize(dm + 1e-4) * .35 * exp(-dl*dl*3.0);
        vec4 mv = viewMatrix * w; gl_Position = projectionMatrix * mv;
        gl_PointSize = uSize * (.45 + aRnd.x*1.1) * uScale / -mv.z;
        vCol = pal(aRnd.w*.55 + p.y*.16 - p.x*.09 + uTime*.018);
        vAng = aRnd.y*6.283 + uTime*(aRnd.x-.5)*.8; vKind = aRnd.z;
        vTw = .55 + .45*sin(uTime*(1.0+aRnd.x*2.0) + aRnd.w*40.0);
      }`,
    fragmentShader: `
      uniform float uOpac; varying vec3 vCol; varying float vAng,vKind,vTw;
      float destello(vec2 uv){ vec2 a=abs(uv); return (sqrt(a.x)+sqrt(a.y))-.62; }
      void main(){
        vec2 uv = gl_PointCoord - .5; uv.y = -uv.y; float c=cos(vAng), s=sin(vAng); uv = mat2(c,-s,s,c)*uv;
        float a;
        if(vKind<.5){ a = 1.0 - smoothstep(-.02,.03,destello(uv)); }
        else if(vKind<.9){ a = 1.0 - smoothstep(.0,.06,abs(destello(uv)+.05)); }
        else { a = pow(max(0.0,1.0-length(uv)*2.0),2.2); }
        if(a<.02) discard;
        gl_FragColor = vec4(vCol*(.75+.55*vTw), a*uOpac*(.35+.5*vTw));
      }`
  });
  grupo.add(new THREE.Points(geo, mat));

  function tam() { const w = innerWidth, h = innerHeight; ren.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); U.uScale.value = h * DPR / (2 * Math.tan(cam.fov * Math.PI / 360)); }
  tam(); addEventListener('resize', tam);

  // dónde va: en el arte de la entrada, o a la derecha adentro de la plataforma
  const mundo = (px, py) => { const v = new THREE.Vector3(px / innerWidth * 2 - 1, -(py / innerHeight * 2 - 1), .5).unproject(cam); const d = v.sub(cam.position).normalize(); return cam.position.clone().add(d.multiplyScalar(-cam.position.z / d.z)); };
  let obj = { x: 2.2, y: 0, k: .9, o: .42 }, cur = { ...obj }, fAct = 0, fObj = 0;
  function ubicar() {
    if (window.C3D) { const r = window.C3D(mundo, FK); fObj = r.f; obj = r.o; return; }   // otra app (el editor) decide dónde y qué figura
    const arte = document.querySelector('.auth .arte'), intro = document.getElementById('intro');
    document.body.classList.toggle('cerebro3d-on', !!arte);
    fObj = arte || document.querySelector('.auth') ? 0 : (RUTA[(location.hash.slice(1) || 'inicio').split('/')[0]] ?? 0);
    if (intro) { obj = { x: 0, y: 0, k: 0, o: 0 }; return; }
    if (arte && arte.offsetWidth) {
      const lg = arte.querySelector('.logo-quieto svg') || arte.querySelector('.logo-quieto'), r = (lg || arte).getBoundingClientRect(), ra = arte.getBoundingClientRect();
      const p = mundo(r.left + r.width / 2, r.top + r.height / 2);
      const wpp = 2 * Math.tan(cam.fov * Math.PI / 360) * cam.position.z / innerHeight;   // unidades del mundo por pixel
      obj = { x: p.x, y: p.y, k: Math.min(1.0, (lg ? Math.min(r.width, r.height) * 1.3 : ra.width * .5) * wpp / 2.9), o: 1 };
    } else if (document.querySelector('.auth')) {                   // entrada en celular: arriba del formulario, tenue
      obj = { x: 0, y: 1.72, k: .3, o: .55 };
    } else {
      const m = innerWidth < 820, p = mundo(innerWidth * (m ? .5 : fObj ? .8 : .84), innerHeight * (m ? .2 : .5));
      obj = { x: p.x, y: p.y, k: (m ? .55 : .95) * FK[fObj], o: m ? .22 : .38 };
    }
  }

  const ray = new THREE.Raycaster(), plano = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0), hit = new THREE.Vector3();
  addEventListener('pointermove', e => { ray.setFromCamera({ x: e.clientX / innerWidth * 2 - 1, y: -(e.clientY / innerHeight * 2 - 1) }, cam); if (ray.ray.intersectPlane(plano, hit)) U.uMouse.value.copy(hit); }, { passive: true });
  addEventListener('hashchange', () => setTimeout(ubicar, 30));
  addEventListener('pointerleave', () => U.uMouse.value.set(99, 99, 0));

  let t0 = performance.now(), n = 0, primera = true, rotY = 0;
  function cuadro(t) {
    requestAnimationFrame(cuadro);
    if (document.hidden) return;
    if (n++ % 20 === 0) ubicar();
    if (fObj !== fAct) { const pos = geo.attributes.position, to = geo.attributes.aTo;
      pos.array.set(U.uT.value < .5 ? pos.array : to.array); to.array.set(forma(fObj)); pos.needsUpdate = to.needsUpdate = true; U.uT.value = 0; fAct = fObj; }
    if (U.uT.value < 1) U.uT.value = Math.min(1, U.uT.value + (t - t0) / 1000 / 1.6);
    const dt = Math.min(.05, (t - t0) / 1000); t0 = t; U.uTime.value += dt;
    const f = primera ? 1 : 1 - Math.pow(.04, dt); primera = false;
    for (const k of ['x', 'y', 'k', 'o']) cur[k] += (obj[k] - cur[k]) * f;
    grupo.position.set(cur.x, cur.y, 0); grupo.scale.setScalar(cur.k);
    if (fAct === 0) rotY += dt * .12;                          // el cerebro gira entero
    else { rotY = Math.atan2(Math.sin(rotY), Math.cos(rotY)); rotY += (Math.sin(U.uTime.value * .25) * .5 - rotY) * (1 - Math.pow(.3, dt)); }   // las figuras planas se mecen de frente
    grupo.rotation.y = rotY; grupo.rotation.x = -.12 + Math.sin(U.uTime.value * .2) * .05;
    U.uOpac.value = cur.o; cv.style.opacity = '1';
    ren.render(esc, cam);
  }
  requestAnimationFrame(cuadro);
})();
