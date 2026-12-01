"""Plantilla del mail de 'olvidé mi contraseña' + datos de envío. Uso (VPS): python3 correo.py SUPER_PASS [SMTP_USER SMTP_PASS]"""
import json, sys, urllib.request, urllib.error
B = "http://127.0.0.1:8790"
def req(m, p, b=None, t=None):
    r = urllib.request.Request(B + p, method=m, data=json.dumps(b, ensure_ascii=False).encode() if b is not None else None,
                               headers={"Content-Type": "application/json", **({"Authorization": t} if t else {})})
    with urllib.request.urlopen(r) as x: return json.loads(x.read() or b"{}")
d = json.load(sys.stdin)  # {"sup","user","pass","prueba"} por stdin
t = req("POST", "/api/collections/_superusers/auth-with-password", {"identity": "admin@sinapsis.local", "password": d["sup"]})["token"]

BODY = """<div style="background:#0B0907;padding:40px 16px;font-family:Arial,Helvetica,sans-serif">
<div style="max-width:520px;margin:0 auto;background:#17120D;border:1px solid #6b5022;border-radius:18px;padding:36px 32px;color:#EDE6D8">
<p style="margin:0 0 6px;font-size:11px;letter-spacing:5px;color:#D9A441;font-weight:bold">SINAPSIS</p>
<h1 style="margin:0 0 16px;font-family:Georgia,serif;font-size:28px;color:#F3EBDD">Creá tu contraseña nueva</h1>
<p style="margin:0 0 24px;font-size:15px;line-height:1.6;color:#B9B2A4">Pediste cambiar tu contraseña. Tocá el botón y elegí una nueva. El enlace vale por 30 minutos.</p>
<p style="margin:0 0 28px"><a href="{APP_URL}/#reset/{TOKEN}" style="display:inline-block;background:#D9A441;color:#1a1206;text-decoration:none;font-weight:bold;letter-spacing:2px;font-size:13px;padding:14px 28px;border-radius:40px">CREAR CONTRASEÑA</a></p>
<p style="margin:0;font-size:12.5px;line-height:1.6;color:#7C766B">Si no lo pediste vos, ignorá este mail: tu contraseña sigue igual.</p>
</div></div>"""

u = req("GET", "/api/collections/users", t=t)
u["resetPasswordTemplate"] = {"subject": "Tu contraseña de SINAPSIS", "body": BODY}
u["resetPasswordToken"] = dict(u.get("resetPasswordToken") or {}, duration=1800)
req("PATCH", f"/api/collections/{u['id']}", u, t)

s = req("GET", "/api/settings", t=t)
meta = dict(s["meta"], appURL="https://app.TU-DOMINIO.com", senderName="SINAPSIS")
cambios = {"meta": meta}
if d.get("user"):
    meta["senderAddress"] = d["user"]
    cambios["smtp"] = {"enabled": True, "host": "smtp.hostinger.com", "port": 465, "username": d["user"], "password": d["pass"], "tls": True, "authMethod": "PLAIN"}
req("PATCH", "/api/settings", cambios, t)
print("plantilla ok; smtp", "configurado" if "smtp" in cambios else "pendiente")
if d.get("prueba"):
    try:
        req("POST", "/api/settings/test/email", {"email": d["prueba"], "template": "password-reset", "collection": "users"}, t); print("mail de prueba enviado")
    except urllib.error.HTTPError as e: print("ERROR prueba", e.code, e.read().decode()[:400])
