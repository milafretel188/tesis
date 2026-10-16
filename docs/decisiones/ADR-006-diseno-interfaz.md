# ADR-006. Diseño visual de la interfaz, catálogo sintético y proveedor de despliegue

- **Estado:** aceptada (15 de octubre de 2026), al cierre del sprint 5 y antes de la implantación.
- **Relacionada con:** RNF01 (capacidad de interacción), RNF04 (seguridad), RNF06 (aplicación instalable);
  Capítulo IV de la tesis (sección «Diseño de la interfaz») y Anexo 5; ADR-002 y ADR-005.

## Contexto

Las funcionalidades de las 20 historias estaban terminadas, pero la interfaz tenía un aspecto básico y las
pantallas mostraban preparaciones «DEMO». Para la implantación y para el Anexo 5 hacía falta una interfaz con
aspecto de plataforma de nutrición y un catálogo con el que se pudiera recorrer el flujo completo.

## Decisiones

| Tema | Decisión | Dónde |
|---|---|---|
| Paleta | Fondo crema `#f6f1e8`, verde salvia `#2d6a4f` como color principal, terracota y mostaza como acentos; un color e ícono por tipo de comida. | `src/index.css` (variables de `:root`) |
| Tipografía | Fraunces (títulos) y Plus Jakarta Sans (textos) con Fontsource, servidas desde la aplicación y guardadas por el *service worker* para funcionar sin conexión. | `main.tsx`, `vite.config.ts` |
| Íconos | Lucide (`lucide-react`), importados uno por uno. | `src/iconos.tsx` y páginas |
| Interacción | Tarjetas y filas que se elevan al pasar el puntero, halo suave que sigue al puntero sobre el fondo (solo con mouse), animación breve al marcar una comida. | `index.css`, `main.tsx` |
| Accesibilidad | Contraste de texto ≥ 4,5:1 (WCAG 2.2 AA) calculado para cada combinación; foco visible; controles principales ≥ 44 px de alto; sin animaciones con `prefers-reduced-motion`. | `index.css` |
| Catálogo sintético | 43 alimentos con nutrientes aproximados y 48 preparaciones peruanas, vinculados a los nombres reales de los productos del SISAP; se carga con los mismos comandos que el catálogo real y se reemplaza al llegar las Tablas y el catálogo revisado. | `datos/insumos/sintetico/` |
| Proveedor | Render, región Virginia (EE. UU.): Python sin contenedores, proceso siempre encendido, PostgreSQL administrado y HTTPS. El consentimiento (`borrador-0.2`) menciona el flujo transfronterizo de datos. | `docs/proyecto/DESPLIEGUE.md`, `app/referencia.py` |

Correcciones encontradas al revisar las pantallas: la API marca como UTC la hora de las extracciones (SQLite
pierde la zona horaria y el panel la mostraba 5 horas adelantada), la lista de compras conserva los gramos
(antes redondeaba a 10 g y mostraba «0 g») y las recetas informan su tiempo de preparación.

## Consecuencias

- El cambio es visual: no altera las historias de usuario ni sus pruebas.
- El catálogo sintético no se usa para resultados: las capturas del Anexo 5 lo declaran.
- Antes de contratar Render hay que confirmar el precio vigente y que el portal del SISAP responda desde
  esa región.
