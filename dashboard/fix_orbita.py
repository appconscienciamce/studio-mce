import json, urllib.request
B="https://app.TU-DOMINIO.com/api"; SUP=open("~/secretos/sinapsis.txt",encoding="utf8").readline().strip().split(" / ")[1]
def api(m,p,b=None,t=None):
    q=urllib.request.Request(B+p,method=m,data=json.dumps(b,ensure_ascii=False).encode("utf8") if b is not None else None,headers={"Content-Type":"application/json; charset=utf-8",**({"Authorization":t} if t else {})})
    with urllib.request.urlopen(q) as x: return json.loads(x.read() or b"{}")
T=api("POST","/collections/_superusers/auth-with-password",{"identity":"admin@sinapsis.local","password":SUP})["token"]
r=api("PATCH","/collections/cursos/records/fdv9nlt3zatfk2d",{
 "titulo":"Órbita","subtitulo":"Tus cuentas publican solas y te traen ventas",
 "descripcion":"Le das una idea o un producto y Órbita arma la cuenta completa, publica todos los días en Instagram y Facebook y, cuando un video funciona, crea variantes solas. Vos mirás el panel.",
 "incluye":"La cuenta armada completa: logo, portada, fijados y destacadas\nPublicación automática todos los días en Instagram y Facebook\nVariantes automáticas de los videos que funcionan\nUn panel con el camino completo: vistas → perfil → clic → venta\nAlta en vivo para dejar tu primera cuenta funcionando"},T)
print(r["titulo"].encode("unicode_escape"), r["incluye"].split("\n")[1].encode("unicode_escape"))
for c in api("GET","/collections/cursos/records?fields=id,titulo,subtitulo,descripcion,incluye",t=T)["items"]:
    print(c["id"], "\ufffd" in json.dumps(c, ensure_ascii=False))
