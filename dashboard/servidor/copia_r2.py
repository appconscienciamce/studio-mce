"""Manda la copia diaria de SINAPSIS a Cloudflare R2 (fuera del VPS) y la prueba.
Uso (VPS): python3 copia_r2.py SUPER_PASS BUCKET ENDPOINT ACCESS_KEY SECRET"""
import json, sys, time, urllib.request, urllib.error
B = "http://127.0.0.1:8790"
def req(m, p, b=None, t=None):
    r = urllib.request.Request(B + p, method=m, data=json.dumps(b).encode() if b is not None else None,
                               headers={"Content-Type": "application/json", **({"Authorization": t} if t else {})})
    try:
        with urllib.request.urlopen(r) as x: return json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("ERROR", m, p, e.code, e.read().decode()[:600]); raise
d = json.load(sys.stdin)  # {"sup","bucket","endpoint","ak","sk"} por stdin, para no dejar llaves en la linea de comandos
sup, bucket, endpoint, ak, sk = d["sup"], d["bucket"], d["endpoint"], d["ak"], d["sk"]
t = req("POST", "/api/collections/_superusers/auth-with-password", {"identity": "admin@sinapsis.local", "password": sup})["token"]
s3 = {"enabled": True, "bucket": bucket, "region": "auto", "endpoint": endpoint.rstrip("/"), "accessKey": ak, "secret": sk, "forcePathStyle": True}
req("PATCH", "/api/settings", {"backups": {"cron": "30 4 * * *", "cronMaxKeep": 7, "s3": s3}}, t)
req("POST", "/api/settings/test/s3", {"filesystem": "backups"}, t)
nombre = "prueba_" + time.strftime("%Y%m%d_%H%M%S") + ".zip"
req("POST", "/api/backups", {"name": nombre}, t)
print("copia en R2:", [b["key"] for b in req("GET", "/api/backups", t=t)])
