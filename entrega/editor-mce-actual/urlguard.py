"""Checks a pasted link before the local server hands it to yt-dlp: public http(s) hosts only.

Rejects userinfo, odd ports, and any host that resolves to a private, loopback, link-local, multicast,
reserved or unspecified address. (yt-dlp resolves the name again, so a hostile DNS that changes its answer
between the two lookups is not covered; the feature is off by default for that reason too.)
"""
import ipaddress
import socket
import urllib.parse


class LinkNoPermitido(ValueError):
    pass


def _publica(ip):
    a = ipaddress.ip_address(ip.split("%")[0])
    if getattr(a, "ipv4_mapped", None):
        a = a.ipv4_mapped
    return a.is_global and not (a.is_multicast or a.is_reserved or a.is_loopback or a.is_link_local or a.is_private)


def revisar(url, resolver=socket.getaddrinfo):
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise LinkNoPermitido("El link tiene que empezar con http:// o https://")
    if u.username or u.password:
        raise LinkNoPermitido("El link no puede llevar usuario ni contraseña.")
    try:
        puerto = u.port
    except ValueError:
        raise LinkNoPermitido("El link tiene un puerto inválido.")
    if puerto not in (None, 80, 443):
        raise LinkNoPermitido("El link usa un puerto no permitido.")
    host = u.hostname
    try:
        ips = [host] if _es_ip(host) else [r[4][0] for r in resolver(host, puerto or 443, proto=socket.IPPROTO_TCP)]
    except OSError:
        raise LinkNoPermitido("No pude encontrar ese sitio.")
    if not ips or not all(_publica(i) for i in ips):
        raise LinkNoPermitido("Ese link apunta a una dirección interna: no se puede usar.")
    return url


def _es_ip(h):
    try:
        ipaddress.ip_address(h)
        return True
    except ValueError:
        return False
