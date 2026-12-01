#!/usr/bin/env python3
"""sinapsis-clientes.py - alta y baja de clientes en el canal de actualizaciones de SINAPSIS.

El kit del cliente vive en el repo privado Sinapsis-Content/cerebro-sinapsis.
El equipo "clientes" tiene SOLO LECTURA. Estar en el equipo = recibe /actualizar.
Salir del equipo = deja de recibir actualizaciones (lo que ya instalo le queda).

USO (usa el gh ya logueado de Alex):
  py -3 sinapsis-clientes.py lista
  py -3 sinapsis-clientes.py alta  <mail-o-usuario-de-github> [nivel 1-4]   # manda la invitacion por mail de GitHub
  py -3 sinapsis-clientes.py baja  <usuario-de-github-o-mail>   # lo saca (o cancela la invitacion pendiente)
  py -3 sinapsis-clientes.py nivel <usuario-de-github> <1-4>                 # sube o baja de nivel (ya miembro)
  py -3 sinapsis-clientes.py paquete <repo> <1-4>                           # un paquete nuevo pasa a ese nivel y los de arriba
  py -3 sinapsis-clientes.py alta  <mail-o-usuario> suelto-anuncios          # compra SOLO el servicio suelto
  py -3 sinapsis-clientes.py sumar <usuario> anuncios                        # agrega un servicio suelto a alguien que ya es cliente
  py -3 sinapsis-clientes.py quitar <usuario> anuncios                       # le saca ese servicio suelto (su nivel queda igual)

NIVELES: equipos anidados clientes > nivel-1 > nivel-2 > nivel-3 > nivel-4. Cada nivel HEREDA lo de abajo.
  clientes = kit base   nivel-1 = pack-editor   nivel-2 = pack-faceless   nivel-3 = pack-orbita   nivel-4 = pack-anuncios
SUELTOS: equipos suelto-<servicio> colgados de clientes (reciben la base + ese paquete, sin nivel). Hoy: suelto-anuncios, suelto-orbita.
  Paquete a un suelto: paquete <repo> suelto-<servicio>  (ej: paquete pack-orbita suelto-orbita)
"""
import json
import subprocess
import sys

ORG = "Sinapsis-Content"
EQUIPO = "clientes"


def gh(*args, metodo="GET", campos=None):
    cmd = ["gh", "api", "-X", metodo]
    for k, v in (campos or {}).items():
        cmd += ["-F" if isinstance(v, int) else "-f", f"{k}={v}"]
    cmd += list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"GitHub respondio error: {r.stderr.strip() or r.stdout.strip()}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def id_equipo():
    return gh(f"orgs/{ORG}/teams/{EQUIPO}")["id"]


def lista():
    activos = gh(f"orgs/{ORG}/teams/{EQUIPO}/members?per_page=100") or []
    pend = gh(f"orgs/{ORG}/invitations?per_page=100") or []
    print(f"Clientes activos ({len(activos)}):")
    for m in activos:
        print(f"  - {m['login']}")
    print(f"Invitaciones sin aceptar ({len(pend)}):")
    for i in pend:
        print(f"  - {i.get('login') or i.get('email')}  (enviada {i['created_at'][:10]})")


def id_equipo_de(nivel):
    if isinstance(nivel, str) and nivel.startswith("suelto-"):
        return gh(f"orgs/{ORG}/teams/{nivel}")["id"]
    return gh(f"orgs/{ORG}/teams/{'nivel-' + str(nivel) if nivel else EQUIPO}")["id"]


def suelto(usuario, servicio, quitar=False):
    eq = f"suelto-{servicio}"
    if quitar:
        gh(f"orgs/{ORG}/teams/{eq}/memberships/{usuario}", metodo="DELETE")
        print(f"{usuario} ya no recibe {servicio}. Su nivel queda igual.")
    else:
        gh(f"orgs/{ORG}/teams/{eq}/memberships/{usuario}", metodo="PUT", campos={"role": "member"})
        print(f"{usuario} ahora tiene {servicio} suelto: le llega al abrir Claude o con /actualizar.")


def alta(quien, nivel=None):
    campos = {"role": "direct_member", "team_ids[]": id_equipo_de(nivel)}
    if "@" in quien:
        campos["email"] = quien
    else:
        campos["invitee_id"] = gh(f"users/{quien}")["id"]
    gh(f"orgs/{ORG}/invitations", metodo="POST", campos=campos)
    print(f"Nivel: {nivel or 'base'}.")
    print(f"Invitacion enviada a {quien}. Tiene que aceptarla en https://github.com/orgs/{ORG}/invitation")


def baja(quien):
    for i in gh(f"orgs/{ORG}/invitations?per_page=100") or []:
        if quien.lower() in ((i.get("login") or "").lower(), (i.get("email") or "").lower()):
            gh(f"orgs/{ORG}/invitations/{i['id']}", metodo="DELETE")
            print(f"Invitacion de {quien} cancelada.")
            return
    if "@" in quien:
        raise SystemExit("Con mail solo se cancelan invitaciones pendientes. Para un cliente activo, usa su usuario de GitHub (ver 'lista').")
    gh(f"orgs/{ORG}/memberships/{quien}", metodo="DELETE")
    print(f"{quien} quedo afuera: ya no recibe actualizaciones.")


def cambiar_nivel(usuario, nivel):
    for n in ["clientes", "nivel-1", "nivel-2", "nivel-3", "nivel-4"]:
        if n != f"nivel-{nivel}":
            subprocess.run(["gh", "api", "-X", "DELETE", f"orgs/{ORG}/teams/{n}/memberships/{usuario}"], capture_output=True)
    gh(f"orgs/{ORG}/teams/nivel-{nivel}/memberships/{usuario}", metodo="PUT", campos={"role": "member"})
    print(f"{usuario} ahora es nivel {nivel}: en su proximo /actualizar (o al abrir Claude) recibe lo de ese nivel.")


def paquete(repo, nivel):
    eq = nivel if str(nivel).startswith("suelto-") else f"nivel-{nivel}"
    gh(f"orgs/{ORG}/teams/{eq}/repos/{ORG}/{repo}", metodo="PUT", campos={"permission": "pull"})
    print(f"{repo} ahora lo recibe {eq}{' y los niveles de arriba' if eq.startswith('nivel-') else ''} (solo lectura).")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("lista", "alta", "baja", "nivel", "paquete", "sumar", "quitar"):
        print(__doc__)
        sys.exit(1)
    if sys.argv[1] == "lista":
        lista()
    elif len(sys.argv) < 3:
        raise SystemExit("Falta el mail o usuario.")
    elif sys.argv[1] == "alta":
        n = sys.argv[3] if len(sys.argv) > 3 else None
        alta(sys.argv[2], n if (n is None or n.startswith("suelto-")) else int(n))
    elif sys.argv[1] in ("sumar", "quitar"):
        if len(sys.argv) < 4:
            raise SystemExit("Falta el servicio (ej: anuncios).")
        suelto(sys.argv[2], sys.argv[3], quitar=sys.argv[1] == "quitar")
    elif sys.argv[1] == "paquete" and len(sys.argv) > 3 and sys.argv[3].startswith("suelto-"):
        paquete(sys.argv[2], sys.argv[3])
    elif sys.argv[1] in ("nivel", "paquete"):
        if len(sys.argv) < 4 or sys.argv[3] not in ("1", "2", "3", "4"):
            raise SystemExit("Falta el nivel (1 a 4).")
        (cambiar_nivel if sys.argv[1] == "nivel" else paquete)(sys.argv[2], int(sys.argv[3]))
    else:
        baja(sys.argv[2])
