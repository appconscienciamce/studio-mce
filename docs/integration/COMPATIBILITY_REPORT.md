# Reporte de compatibilidad · MCE Studio

| Dato | Valor |
|---|---|
| Versión entregada | studio-integration-vX.Y.Z |
| Commit | |
| Contrato del kit | 1.0.0 |
| Fecha | 2026-12-16 (en curso) |
| Entrega (E0–E5) | E0 en curso |
| Resultado | No listo (E0 en curso) |

## 1. Resumen
Tres a cinco líneas: qué puede hacer hoy una persona de punta a punta y qué no.

## 2. Funcionalidades
| Funcionalidad | Estado (completa / parcial / no iniciada) | Evidencia | Notas |
|---|---|---|---|

## 3. Integraciones
Estado: **real** (probado contra el servicio verdadero), **mock** (simulado) o **pendiente**.
| Puerto | Estado | Qué se probó | Qué falta para que sea real | Dueño |
|---|---|---|---|---|
| FileStorage | mock | | | MCE |
| EngineRunner | | | | MCE |
| TranscriptionRunner | | | | MCE |
| StudioAi | | | | MCE |
| BrandContextPort | | | | MCE |
| ContentLink | | | | MCE |
| UsageRecorder / BudgetGate | | | | MCE |
| RateLimiter | | | | MCE |
| AuditPort | | | | MCE |
| SocialPublisher | | | | Alex |
| TokenProvider / PublicMedia | | | | MCE |

## 4. Desvíos del contrato
| Contrato | Desvío | Motivo | Decisión en DECISIONS.md |
|---|---|---|---|
Si no hay: "Ninguno".

## 5. PS-STUDIO
| Caso | Test | Puro | Base | Resultado |
|---|---|---|---|---|

## 6. Migraciones propuestas
| Archivo | Qué hace | Toca tablas de Business | Probada dos veces |
|---|---|---|---|

## 7. Motor
| kind | 30 s | 60 s | 3 min | RAM máx. | CPU·s |
|---|---|---|---|---|---|
Imagen: tamaño, digest base, build de ffmpeg. Equipo de medición: procesador, memoria, límites del contenedor, navegador.

## 8. Dependencias nuevas
| Paquete | Versión | Licencia | Dónde | Por qué | Cumple §18.1 |
|---|---|---|---|---|---|

## 9. Seguridad
Escaneo de secretos, auditoría de dependencias, hallazgos abiertos (sin valores).

## 10. Problemas conocidos y riesgos
| Problema | Impacto | Cómo reproducirlo | Plan |
|---|---|---|---|

## 11. Avisos para MCE (no frenan el trabajo)
| Tema | Valor que usé | Recomendación |
|---|---|---|

## 12. Declaración
Confirmo que lo marcado como "real" fue probado contra el servicio verdadero, que no se usan credenciales
personales como infraestructura, que no hay secretos ni datos personales, y que
AUTHORSHIP_AND_LICENSES.md está completo.
Nombre y fecha:
