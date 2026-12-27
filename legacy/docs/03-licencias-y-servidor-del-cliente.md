# 03 · Licencias y servidor del cliente

## El modelo

Cada cliente tiene **su propio editor en su propio VPS**, con nuestra marca. Nuestro servidor solo guarda las licencias y las llaves:
eso es texto y casi no consume.

- **Licencia por empresa**, con usuarios ilimitados y una cantidad fija de **marcas** (la base es 1 marca; cada marca extra se paga).
  Por usuario **no**, porque se comparte la clave y se pierde el control. Este esquema frena a la agencia que edita para muchos negocios.
- El código de licencia es **de un solo uso**: al activarse queda atado a la huella del servidor (`machine-id` + disco raíz).
  En otro servidor se rechaza.
- El editor del cliente se chequea con nuestro servidor **cada 6 horas**. Si cortamos la licencia, deja de editar.
  Sin internet sigue funcionando hasta que vence el último permiso firmado (**10 días**).
- Firma **Ed25519**: la clave privada nunca sale de nuestro servidor; el cliente solo tiene la pública.
- El motor del cliente va **compilado con Cython** (`editor-app/paquete/armar_paquete.sh`), no como código legible.
  A eso se suma un contrato de licencia de uso.

## Piezas

| Archivo | Qué hace |
|---|---|
| `licencias/licencias.py` | Servidor y administración: `nueva`, `lista`, `cortar`, `activar`, `liberar`, `comando`, `servir` |
| `licencias/instalar.sh` | Instalador que corre el cliente en su VPS: arma motor + app + dominio y activa la licencia |
| `editor-app/licencia.py` | Lado del cliente (va compilado): huella, chequeo cada 6 h y gracia |
| `editor-app/paquete/` | Arma el paquete compilado (`editor-consciente.tgz`) |
| `editor-app/servidor.py` | El mismo servidor sirve los dos modos: **SINAPSIS** (nuestro VPS, código fuente) y **CLIENTE** (`config.json` con `"modo":"cliente"`, motor compilado y licencia) |

## Estado

La licencia se probó de punta a punta (8 de 8 chequeos) y el cliente compilado se probó en un VPS.
**Falta:** el límite de marcas en la app (hoy no existe) y probar el instalador en un VPS nuevo desde cero.
