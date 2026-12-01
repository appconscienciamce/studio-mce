// Tu Editor Consciente: solo existe para que el navegador permita "Instalar como app" (Windows y Mac).
// No guarda nada ni intercepta pedidos: todo va directo al servidor.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
