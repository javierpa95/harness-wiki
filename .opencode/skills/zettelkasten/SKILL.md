---
name: zettelkasten
description: "Trigger: zettelkasten, basb, nota atómica, nota permanente, literatura, fugaz, madurez, semilla, brote, perenne, moc, cómo tomar notas, destilar notas. Método opcional Zettelkasten + BASB integrado con YAML v3.0 (absorbe zettelkasten-teoria)."
license: MIT
compatibility: opencode, antigravity, claude-code
metadata:
  author: "harness-wiki"
  version: "2.0"
---

# zettelkasten — método práctico de notas conectadas (opcional)

Combina la destilación progresiva (**BASB**: capturar → destilar → expresar) con el método
**Zettelkasten** de Luhmann (absorbiendo `zettelkasten-teoria`). Es **opcional**: úsalo en los
vaults de aprendizaje o investigación donde aporte claridad; no impone burocracia donde no hace
falta.

## Principios operativos

1. **Tres etapas, sin fricción:**
   - **Fugaz (captura):** pensamiento suelto en [`CAPTURA.md`](../../../CAPTURA.md) (solo humano).
   - **Literatura / fuente:** qué dijo un libro, artículo o charla → nota `tipo: recurso` o
     `tipo: libro` con `fuente`/`url`/`autor`.
   - **Zettel (permanente):** **una sola idea atómica**, escrita en tus propias palabras y
     enlazada a otras notas (`tipo: zettel`).
2. **Atomicidad práctica:** si un título necesita una *"y"* entre dos ideas independientes,
   divídelo en dos `zettel` enlazados.
3. **El enlace vale más que la carpeta:** antes de cerrar una nota nueva, busca notas existentes
   (`buscar.py` o MCP `vaultgraph` → `buscar`) y enlaza qué apoya, matiza o contradice.
4. **Madurez en YAML v3.0 (no `estado`):**
   - `madurez: semilla` — borrador inicial recién destilado.
   - `madurez: brote` — idea desarrollada con al menos 2 enlaces significativos.
   - `madurez: perenne` — nota consolidada, clara y verificada a lo largo del tiempo.
5. **MOCs (Maps of Content):** cuando un tema acumula 6–10 notas sueltas, crea un índice
   `tipo: moc` que las agrupe por sentido sin duplicar su contenido.

## Flujo rápido: destilar captura → zettel v3.0

1. Toma una idea de `CAPTURA.md` o de un `recurso`/`libro`.
2. Comprueba con `buscar.py "<tema>"` si ya existe una nota que cubriría la idea (mejor enriquecer
   que duplicar).
3. Crea la nota con `nota.py crear --vault <vault> --titulo "..." --tipo zettel --madurez semilla`
   (garantiza `tipo` + `created` válidos según `config.json` v3.0).
4. Escribe la idea en 1–3 párrafos claros + sección `## Conexiones` con wikilinks `[[...]]`.
5. Enlaza la nota en su `moc` o en `<vault>/index.md`, registra en `<vault>/log.md` y valida con
   `check_schema.py --vault <vault>` y `find_broken.py --vault <vault>`.
