---
name: git-vault
description: "Trigger: git, commit, cierre de sesión, historial, cierre_sesion.py, cambios pendientes, subir cambios. Flujo Git genérico y opcional para Harness-Wiki: commits atómicos tipo(ámbito) y cierre limpio."
license: MIT
compatibility: opencode, antigravity, claude-code
metadata:
  author: "harness-wiki"
  version: "2.0"
---

# git-vault — versionado limpio y opcional del segundo cerebro

Git es **recomendado pero opcional** en Harness-Wiki (local-first). Cuando el repositorio tiene
Git activo, esta skill mantiene un historial legible, atómico y seguro sin imponer vocabularios
privados.

## Reglas duras

1. **Un solo repositorio en la raíz.** Jamás ejecutes `git init` dentro de un vault individual.
2. **Nunca `git push --force` ni `git push -f`** (ni reescritura destructiva de historial) sin
   instrucción explícita del humano.
3. **Nunca versionar secretos ni estado efímero:** verifica que `.env*`, `credentials/`,
   `_private/`, `_local/`, `_no-sync/`, `.opencode/state/` y `_artefactos/` permanecen fuera de
   Git (cubiertos por `.gitignore` y `guard_pre_tool.py`).
4. **Commits atómicos:** un commit = un cambio coherente. Si el mensaje necesita una *"y"* entre
   temas no relacionados, divídelo.

## Formato genérico de commit (`AGENTS.md` §3)

```text
tipo(ámbito): descripción breve en imperativo y minúscula
```

- **Tipos:** `feat` (nota/vault/capacidad nueva), `docs` (ampliar/editar notas o doc), `fix`
  (corregir error, enlace o YAML), `refactor` (mover/renombrar/archivar), `chore` (índices,
  permisos, `.gitignore`, rotación de memoria).
- **Ámbito:** abierto y descriptivo — el nombre del vault tocado (`estudio`, `proyectos`,
  `ejemplo`) o del componente (`raiz`, `harness`, `scripts`, `skills`, `memoria`).

## Ritual de cierre de sesión

1. Ejecuta el asistente genérico de cierre:
   ```bash
   python .opencode/scripts/cierre_sesion.py
   ```
   Valida `esquema`, `harness`, `enlaces` y `sync`, y agrupa los cambios por carpeta proponiendo
   commits atómicos (si no hay Git, informa sin fallar).
2. Revisa `git status` y `git diff --stat` para confirmar que no se colaron temporales ni claves.
3. Si el humano aprueba (o si estás cerrando un cambio que tú ejecutaste según `AGENTS.md` §3),
   haz `git add` selectivo por grupo y commitea con mensajes claros.
4. No hagas `git push` automático sin confirmación del humano.
