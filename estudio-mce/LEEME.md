# Estudio MCE

El editor de video con IA de **Consciencia MCE**. Es el mismo motor y la misma app que *Tu Editor Consciente* (ver `editor-app/`), con la identidad visual del bootcamp «Creadores Conscientes».

## Qué cambia respecto del editor base

- **Identidad:** escritorio oscuro y cálido (`#080808`, texto blanco hueso `#f5f5f3`). Títulos en Averia Serif Libre, la interfaz en DM Sans y las etiquetas y los datos en DM Mono.
- **Ventanas:** el acceso, el progreso (`progreso.log`), el corte (`corte.txt`) y cada estilo (`basico.mp4`, `cine.mp4`...) son ventanas con semáforos que se encienden al pasar el mouse.
- **Dorado:** aparece una sola vez por pantalla, en la acción principal (Entrar, Editar mi video, Aprobar y seguir, Descargar). Las acciones secundarias usan el botón blanco.
- **Marca:** isotipo plateado (`atlas-sticker.webp`) sobre fondo oscuro e íconos de app con el isotipo negro sobre papel `#f1f0eb`.
- **Muestras de estilos:** en blanco y negro; se ven a color al pasar el mouse o al elegirlas.
- **Instalador de Windows:** crea el acceso «Estudio MCE».

La lógica, el servidor y el motor no cambian.

## Cómo se arma

`tema/aplicar_tema.py` toma el editor base y le aplica la piel (`tema.css` más los reemplazos de textos y logos). Si el editor cambia y un reemplazo ya no encaja, frena y dice cuál.

```bash
python tema/aplicar_tema.py <carpeta-del-editor> <carpeta-de-salida>
```

Lo instalás igual que el editor base (ver `docs/` y `editor-app/licencias/instalar.sh`) y lo apuntás a tu dominio. Por ejemplo, `estudio.conscienciamce.com`.

**Fuente de la identidad:** BRANDING.md de Consciencia MCE (2026-12-01). Fuentes con licencia SIL OFL (Google Fonts).
