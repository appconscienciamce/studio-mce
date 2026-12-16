# kit/ui · Primitivas visuales de Business

Código real de presentación de Business (solo se neutralizaron comentarios). Es propiedad de MCE y se comparte
únicamente para construir Studio. **Solo lectura**: no se edita ni se copia a `business-module/`, porque en Business
estos archivos ya existen.

| Ruta en el kit | Ruta de import en tu código |
|---|---|
| `shared/ui/*.tsx` | `@/shared/ui/<archivo>` |
| `shared/lib/utils.ts` (`cn`), `shared/lib/theme.ts` | `@/shared/lib/<archivo>` |
| `app/page-header.tsx` (`Page`, `PageHeader`, `Section`) | `@/app/(app)/_components/page-header` |

En el `tsconfig.json` del harness (ajustá la ruta relativa al kit):

```json
{
  "compilerOptions": {
    "paths": {
      "@/shared/*": ["../kit/ui/shared/*"],
      "@/app/(app)/_components/page-header": ["../kit/ui/app/page-header"]
    }
  }
}
```

Tailwind v4 tiene que escanear estos archivos: sumá `@source "../kit/ui";` al CSS del harness, junto con
`kit/tokens/tokens.css`.

Dependencias: `react` 19, `radix-ui` ^1.8.4, `class-variance-authority` ^0.7.1, `clsx` ^2.1.1,
`tailwind-merge` ^3.7.3, `lucide-react` ^1.91.0, `cmdk` ^1.1.1, `sonner` ^2.0.8.

Uso, variantes y reglas: `02_MCE_STUDIO_DESIGN_SYSTEM.md` §4. Lo que Studio necesita y acá no está (canvas, línea de
tiempo, selector de color, etc.) lo construís vos siguiendo ese documento.
