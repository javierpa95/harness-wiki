---
updated: 2026-12-22
tags: [presentacion, demo, onboarding, documentacion]
---
# Presentación de Harness-Wiki

> **En línea (GitHub Pages):** <https://javierpa95.github.io/harness-wiki/>

Material para enseñar el sistema y grabar una **demo de onboarding**:

| Fichero | Qué es |
|---|---|
| [`index.html`](index.html) | **Presentación HTML interactiva** (13 diapositivas, sin dependencias ni servidor) vinculada a la versión de `CHANGELOG.md`. |
| [`presentacion.md`](presentacion.md) | Deck editable en Markdown, listo para **Slides** de Obsidian (o cualquier visor de slides Markdown). Las diapositivas se separan con `---`. |
| [`guion.md`](guion.md) | Notas del ponente slide a slide, con tiempos, checklist de grabación y guion de la demo. |
| [`obsidian-slides-theme.css`](obsidian-slides-theme.css) | Tema opcional para el plugin Slides de Obsidian (más legible en vídeo). |

## Cómo pasarla

### Opción A — Presentación HTML interactiva (recomendada para publicar o compartir)

Abre la presentación en línea en <https://javierpa95.github.io/harness-wiki/> o abre
[`index.html`](index.html) directamente en cualquier navegador (no requiere servidor ni
conexión a internet salvo las fuentes tipográficas; sin red usa fuentes del sistema).

- **Atajos:** `←` / `→` o `Espacio` para avanzar, `Home` / `End`, **`G`** para abrir el índice
  visual de 13 diapositivas y `Esc` para cerrarlo.
- **Enlaces directos por diapositiva:** usa `#1`…`#13` (por ejemplo, `#3` arquitectura global,
  `#5` construir un vault con LLM-Wiki, `#6` sistema de memoria, `#11` skills activas).
- **Exportar a PDF:** `Ctrl+P` / `Cmd+P` en horizontal (cada diapositiva ocupa una página).

#### Publicación en GitHub Pages

Cada push a `master` que toque `presentacion/` despliega esa carpeta en
<https://javierpa95.github.io/harness-wiki/> con [`.github/workflows/pages.yml`](../.github/workflows/pages.yml)
(también se puede lanzar a mano con `workflow_dispatch`). El artefacto publicado es solo
`presentacion/`: si añades recursos locales, déjalos dentro de esa carpeta; para enlazar
ficheros del repo (como `CHANGELOG.md`) usa la URL de GitHub, no rutas `../`.

#### Cómo mantenerla al día con cada versión

`index.html` declara `<meta name="harness-wiki-version" content="X.Y.Z">` en su `<head>`.
`check_sistema.py` (y por tanto `gate.py` y CI) comprueba automáticamente que coincide con la
última versión `## [X.Y.Z]` de [`../CHANGELOG.md`](../CHANGELOG.md). Al publicar una versión
nueva, actualiza la presentación y su etiqueta `harness-wiki-version` en el mismo cambio.

### Opción B — Obsidian (deck Markdown editable)

1. Abre la carpeta del repositorio como vault de Obsidian.
2. Activa el plugin principal **Slides**: *Ajustes → Plugins principales → Slides*.
3. Abre [`presentacion.md`](presentacion.md) y ejecuta la paleta de comandos (Ctrl/Cmd + P) →
   **"Slides: Start presentation"** (en español: *Slides: Empezar presentación*).
4. Navega con `→`, `↓`, `Espacio`; retrocede con `←`; sal con `Esc`.

**Tema opcional para grabar:** copia `obsidian-slides-theme.css` a `.obsidian/snippets/` de tu
vault (esa carpeta está en `.gitignore`) y actívalo en *Ajustes → Apariencia → Fragmentos CSS*.
Sin el snippet también se ve correctamente, solo que con el estilo por defecto.

### Opción C — otro visor de slides Markdown

`presentacion.md` usa separadores `---` estándar; funciona en Marp, `reveal-md`, VS Code u
otro visor de Markdown que acepte separadores de diapositiva.

## Grabar la demo de onboarding

En [`guion.md`](guion.md) tienes el checklist previo, los tiempos y el paso a paso de la demo.
La idea: clonar limpio → abrir en Obsidian → decir **"quiero empezar"** → seguir el onboarding
real (`onboarding-profesor` / `/start`) → terminar con `gate.py` en verde.

> **Regla de oro al grabar:** nada de claves API, `.env` ni datos personales en pantalla. El
> repositorio de demo debe ser un clon limpio, no tu vault personal.
