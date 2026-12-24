import sys, json, time, urllib.request
import studio_home as _home
sys.path.insert(0, str(_home.CREATIVOS / "metodo-6c" / "scripts"))
import apimart
def img(prompt, salida, modelo="seedream-4.5", size="4:5", extra=None):
    cuerpo = {"model": modelo, "prompt": prompt, "size": size, "n": 1}
    if extra: cuerpo.update(extra)
    r = apimart.pedir("POST", "/images/generations", cuerpo)
    if "error" in r or not r.get("data"): return {"estado": "rechazado", "r": r}
    tid = r["data"][0].get("task_id")
    fin = time.time() + 300
    while time.time() < fin:
        time.sleep(5)
        d = (apimart.pedir("GET", f"/tasks/{tid}").get("data") or {})
        if d.get("status") == "completed":
            res = d.get("result") or {}
            ims = res.get("images") or res.get("data") or []
            u = ims[0].get("url") if ims else None
            u = u[0] if isinstance(u, list) else u
            urllib.request.urlretrieve(u, salida)
            return {"estado": "ok", "costo": d.get("cost"), "salida": salida}
        if d.get("status") in ("failed", "cancelled"): return {"estado": d.get("status"), "d": d}
    return {"estado": "timeout", "task": tid}
if __name__ == "__main__":
    print(json.dumps(img(sys.argv[1], sys.argv[2]), ensure_ascii=False, default=str)[:800])
