h=open('index.html',encoding='utf8').read()
R=[
("family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Inter:wght@300;400;500;600","family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,700;1,800&family=Montserrat:wght@600;700;800&family=Poppins:wght@400;500;600;700"),
("--serif:'Cormorant Garamond',Georgia,serif; --sans:'Inter',system-ui,sans-serif;","--serif:'Playfair Display',Georgia,serif; --sans:'Poppins',system-ui,sans-serif; --ancha:'Montserrat',system-ui,sans-serif;"),
("--negro:#0B0B0D; --negro2:#121214; --panel:#151517; --panel2:#1B1B1E; --linea:#2A2824;","--negro:#0D0A08; --negro2:#130F0B; --panel:#17120D; --panel2:#1E1811; --linea:#3A2E1C;"),
("""  background:radial-gradient(1200px 600px at 75% -10%,rgba(217,164,65,.10),transparent 60%),
             radial-gradient(900px 500px at -10% 110%,rgba(217,164,65,.06),transparent 60%)}""","""  background:radial-gradient(1400px 800px at 20% 0%,rgba(74,52,26,.55),transparent 65%),
             radial-gradient(900px 600px at 100% 100%,rgba(60,40,18,.35),transparent 60%),
             linear-gradient(180deg,#140F0A,#0B0907)}"""),
(".eyebrow{font-size:10.5px;letter-spacing:.32em;text-transform:uppercase;color:var(--oro);font-weight:500}",".eyebrow{font-family:var(--ancha);font-size:11px;letter-spacing:.38em;text-transform:uppercase;color:var(--oro);font-weight:800}"),
("h1,h2,h3{font-family:var(--serif);font-weight:500;letter-spacing:.01em}\nh1{font-size:44px;line-height:1.05} h2{font-size:30px;line-height:1.1} h3{font-size:22px;line-height:1.2}",
 "h1,h2,h3{font-family:var(--serif);font-weight:700;letter-spacing:-.005em;color:#F3EBDD}\nh1{font-size:48px;line-height:1.05} h2{font-size:30px;line-height:1.12} h3{font-size:21px;line-height:1.25}\nh1 em,h2 em,h3 em{font-style:italic;font-weight:800;background:linear-gradient(180deg,#F7DC9A,#D9A441);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;padding-right:.06em}"),
(".card{background:linear-gradient(180deg,rgba(27,27,30,.92),rgba(18,18,20,.92));border:1px solid var(--linea);",".card{background:linear-gradient(160deg,rgba(38,29,18,.75),rgba(16,12,9,.88));border:1px solid rgba(217,164,65,.18);"),
(".card.oro{border-color:rgba(217,164,65,.35)}",".card.oro{border-color:rgba(217,164,65,.5);box-shadow:0 0 0 1px rgba(217,164,65,.06),0 0 40px rgba(217,164,65,.10)}"),
(".tag{display:inline-flex;align-items:center;gap:6px;font-size:10px;letter-spacing:.18em;text-transform:uppercase;padding:4px 10px;border-radius:20px;border:1px solid var(--linea);color:var(--hueso2)}",
 ".tag{display:inline-flex;align-items:center;gap:6px;font-family:var(--ancha);font-weight:700;font-size:10px;letter-spacing:.16em;text-transform:uppercase;padding:5px 12px;border-radius:30px;border:1.5px solid rgba(217,164,65,.35);color:var(--hueso);background:rgba(11,9,7,.5)}"),
(".tag.oro{border-color:var(--oroOsc);color:var(--oro)}",".tag.oro{border-color:var(--oro);color:var(--oro2)}"),
(".btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:12px 20px;border-radius:12px;font-size:12px;letter-spacing:.18em;text-transform:uppercase;font-weight:500;transition:.2s}",
 ".btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:13px 24px;border-radius:40px;font-family:var(--ancha);font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;font-weight:800;transition:.2s}"),
(".btn.linea{border:1px solid var(--linea);color:var(--hueso)}",".btn.linea{border:1.5px solid var(--oro);color:var(--hueso);background:rgba(11,9,7,.4)}"),
(".btn.chico{padding:8px 12px;font-size:10.5px}",".btn.chico{padding:9px 16px;font-size:10px}"),
(".check i{width:18px;height:18px;border-radius:50%;border:1px solid var(--oroOsc);flex:none;margin-top:2px;display:grid;place-items:center;font-style:normal;font-size:10px;color:var(--oro)}",
 ".check{font-weight:600;font-size:15px}\n.check i{width:24px;height:24px;border-radius:50%;background:linear-gradient(180deg,#F0C873,#D9A441);flex:none;display:grid;place-items:center;font-style:normal;font-size:12px;font-weight:800;color:#1a1206}"),
(".filtros button{padding:7px 14px;border-radius:20px;border:1px solid var(--linea);",".filtros button{font-family:var(--ancha);font-weight:700;padding:8px 16px;border-radius:30px;border:1.5px solid rgba(217,164,65,.3);"),
(".opciones button{padding:9px 14px;border-radius:20px;border:1px solid var(--linea);font-size:13px;color:var(--hueso2)}",".opciones button{padding:9px 16px;border-radius:30px;border:1.5px solid rgba(217,164,65,.3);font-size:13px;font-weight:600;color:var(--hueso)}"),
(".tabs button{padding:12px 16px;font-size:11px;letter-spacing:.24em;",".tabs button{font-family:var(--ancha);font-weight:800;padding:12px 16px;font-size:11px;letter-spacing:.28em;"),
(".nav .grupo{font-size:10px;letter-spacing:.28em;",".nav .grupo{font-family:var(--ancha);font-weight:800;font-size:9.5px;letter-spacing:.32em;"),
(".nav button{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:12px;",".nav button{display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:30px;font-weight:500;"),
(".marca b{font-family:var(--serif);font-size:22px;font-weight:600;letter-spacing:.22em}",".marca b{font-family:var(--ancha);font-size:17px;font-weight:800;letter-spacing:.32em;color:#F3EBDD}"),
(".dato b{display:block;font-family:var(--serif);font-size:24px;font-weight:500;",".dato b{display:block;font-family:var(--serif);font-size:22px;font-weight:700;"),
(".pista b{font-family:var(--serif);font-size:19px;font-weight:500;display:block}",".pista b{font-family:var(--serif);font-size:19px;font-weight:700;display:block}"),
("body{background:var(--negro);","body{background:#0B0907;"),
]
for o,n in R:
    assert o in h, o[:60]
    h=h.replace(o,n)
open('index.html','w',encoding='utf8').write(h)

a=open('app.js',encoding='utf8').read()
A=[
('este es tu centro.</h1>','este es tu <em>centro</em>.</h1>'),
('<h1 style="margin:10px 0 12px">Tu contenido,<br><em>en piloto automático</em>.</h1>','<h1 style="margin:10px 0 12px">Tu contenido,<br>en piloto <em>automático</em>.</h1>'),
('<h2 style="margin:8px 0 22px">Entrá a tu centro</h2>','<h2 style="margin:8px 0 22px">Entrá a tu <em>centro</em></h2>'),
('<h2 style="margin:8px 0 8px">Activá tu acceso</h2>','<h2 style="margin:8px 0 8px">Activá tu <em>acceso</em></h2>'),
('sos ${dh.tipo} ${dh.perfil}</h1>','sos <em>${dh.tipo}</em> ${dh.perfil}</h1>'),
('<h1 style="margin:6px 0">Todo lo que tenés para crear</h1>','<h1 style="margin:6px 0">Todo lo que tenés para <em>crear</em></h1>'),
('<h1 style="margin:6px 0 4px">Estudio Lumen</h1>','<h1 style="margin:6px 0 4px">Estudio <em>Lumen</em></h1>'),
('<h1 style="margin:6px 0 4px">Órbita</h1>','<h1 style="margin:6px 0 4px"><em>Órbita</em></h1>'),
('Armamos tu marca y tu sistema de ventas, juntos.</h1>','Armamos tu marca y tu sistema de ventas, <em>juntos</em>.</h1>'),
('<h1 style="margin:6px 0 4px">Tu plan</h1>','<h1 style="margin:6px 0 4px">Tu <em>plan</em></h1>'),
('De Destello a Constelación</h1>','De Destello a <em>Constelación</em></h1>'),
('Tus logros reales</h1>','Tus logros <em>reales</em></h1>'),
('<h2 style="margin:8px 0 6px">Empecemos por vos</h2>','<h2 style="margin:8px 0 6px">Empecemos por <em>vos</em></h2>'),
('<h2 style="margin:8px 0 6px">Tu carta personal</h2>','<h2 style="margin:8px 0 6px">Tu carta <em>personal</em></h2>'),
('<h2 style="margin:8px 0 6px">Tu proyecto hoy</h2>','<h2 style="margin:8px 0 6px">Tu proyecto <em>hoy</em></h2>'),
('<h2>Instalalo una vez</h2>','<h2>Instalalo <em>una vez</em></h2>'),
('<h2>Usarlo es pedirlo</h2><p class="muted" style="margin:6px 0 18px">Dejá tu video crudo en la carpeta <b>crudos</b> y pedí con palabras.</p>',
 '<h2>Usarlo es <em>pedirlo</em></h2><p class="muted" style="margin:6px 0 18px">Dejá tu video crudo en la carpeta <b>crudos</b> y pedí con palabras.</p><div class="fila" style="flex-wrap:wrap;gap:12px;margin-bottom:20px"><span class="tag oro" style="font-size:12px;padding:9px 18px">📱 Vos grabás</span><span style="color:var(--oro)">→</span><span class="tag oro" style="font-size:12px;padding:9px 18px">🧠 Claude edita</span><span style="color:var(--oro)">→</span><span class="tag oro" style="font-size:12px;padding:9px 18px">🎬 Video listo</span></div>'),
]
for o,n in A:
    assert o in a, o[:60]
    a=a.replace(o,n)
open('app.js','w',encoding='utf8').write(a)
print('ok')
