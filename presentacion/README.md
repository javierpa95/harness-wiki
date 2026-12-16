---
updated: 2026-12-16
tags: [presentacion, demo, onboarding, documentacion]
---
# Presentación de Harness-Wiki

Material para enseñar el sistema y grabar una **demo de onboarding**:

| Fichero | Qué es |
|---|---|
| [`presentacion.md`](presentacion.md) | Deck editable en Markdown, listo para **Slides** de Obsidian (o cualquier visor de slides Markdown). Las diapositivas se separan con `---`. |
| [`guion.md`](guion.md) | Notas del ponente slide a slide, con tiempos, checklist de grabación y guion de la demo. |
| [`obsidian-slides-theme.css`](obsidian-slides-theme.css) | Tema opcional para el plugin Slides de Obsidian (más legible en vídeo). |

## Cómo pasarla

### Opción A — Obsidian (la más natural para este repo)

1. Abre la carpeta del repositorio como vault de Obsidian.
2. Activa el plugin principal **Slides**: *Ajustes → Plugins principales → Slides*.
3. Abre [`presentacion.md`](presentacion.md) y ejecuta la paleta de comandos (Ctrl/Cmd + P) →
   **"Slides: Start presentation"** (en español: *Slides: Empezar presentación*).
4. Navega con `→`, `↓`, `Espacio`; retrocede con `←`; sal con `Esc`.

**Tema opcional para grabar:** copia `obsidian-slides-theme.css` a `.obsidian/snippets/` de tu
vault (esa carpeta está en `.gitignore`) y actívalo en *Ajustes → Apariencia → Fragmentos CSS*.
Sin el snippet también se ve correctamente, solo que con el estilo por defecto.

### Opción B — otro visor de slides Markdown

`presentacion.md` usa separadores `---` estándar; funciona en Marp, `reveal-md`, VS Code u
otro visor de Markdown que acepte separadores de diapositiva.

## Grabar la demo de onboarding

En [`guion.md`](guion.md) tienes el checklist previo, los tiempos y el paso a paso de la demo.
La idea: clonar limpio → abrir en Obsidian → decir **"quiero empezar"** → seguir el onboarding
real (`harness-guide` + `references/primer-uso.md`) → terminar con `check_sistema.py` en verde.

> **Regla de oro al grabar:** nada de claves API, `.env` ni datos personales en pantalla. El
> repositorio de demo debe ser un clon limpio, no tu vault personal.
