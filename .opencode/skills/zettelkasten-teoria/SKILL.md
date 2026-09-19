---
name: zettelkasten-teoria
description: "Trigger: zettelkasten, teoría de notas, Luhmann, nota permanente, nota fugaz, nota de literatura, atomicidad, método de notas, ¿cómo tomo notas?. La TEORÍA del método Zettelkasten (opcional) para quien quiera aplicarlo a sus notas. No impone reglas: las del sistema están en los contratos."
license: Apache-2.0
compatibility: opencode
metadata:
  author: "Javier Peñate + opencode"
  version: "1.0"
---

# zettelkasten-teoria — el método, para usarlo si conviene

## Activation Contract

Cargarla cuando el humano pregunte por Zettelkasten o quiera aplicar el método a sus notas.
Es OPCIONAL: se usa si convence, y si no, no. NO define reglas del sistema — eso lo hacen
los contratos (`AGENTS.md`, `index.md`).

## Hard Rules (del método, Luhmann)

1. **Tres tipos de nota:** *fugaz* (captura sin filtrar), *literatura* (qué dijo la fuente,
   con cita), *permanente* (UNA idea, en tus palabras, escrita para entenderse años después).
2. **Atomicidad:** una idea = una nota. Si necesitas una "y", son dos notas.
3. **El valor está en el ENLACE, no en la carpeta:** cada nota permanente nace enlazada
   a otra(s). La red es el conocimiento; el archivo, solo el contenedor.
4. **Opcional por diseño:** si un tema no lo pide, no se fuerza. Es una herramienta, no una religión.

## Decision Gates

| Situación | Acción |
|---|---|
| Idea suelta en la cabeza | CAPTURA.md (nota fugaz) |
| Fuente con algo aprovechable | nota de literatura (tipo `recurso`, con `fuente`/`url`) |
| La idea vuelve o la quieres cultivar | destilar a nota permanente (tipo `zettel`) |
| El tema crece | MOC como índice (tipo `moc`) |

## Execution Steps (destilar fugaz → permanente)

1. Elige LA idea de la nota fugaz; descarta el resto sin culpa.
2. Escríbela EN TUS PALABRAS, una idea, título afirmativo.
3. Enlaza: ¿qué notas anteriores la apoyan, contradicen o refinan?
4. Regístrala en el MOC del tema (índice, no contenido).
5. YAML según `config.json` y la Regla de oro del `index.md` de la raíz.

## Output Contract

Notas con frontmatter válido (valores cerrados de `config.json`), enlazadas y registradas en
su MOC. Si el tema no amerita nota permanente, se dice y no se crea.

## References

- `index.md` de la raíz — Regla de oro: dónde vive cada cosa.
- `config.json` — valores cerrados del YAML (`zettel`, `moc`, `recurso`…).
- `CAPTURA.md` de la raíz — la bandeja donde nace toda nota fugaz.
