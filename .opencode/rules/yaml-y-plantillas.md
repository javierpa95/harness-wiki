---
updated: 2026-12-14
tags: [meta, rules, yaml, esquema, plantillas]
---
# Regla de YAML v3.0 y plantillas

Esta regla detalla cómo escribir, validar y migrar el frontmatter de notas según
[`config.json`](../../config.json) (v3.0) y `.opencode/scripts/_esquema.py`.

## 1. Campos mínimos y fechas

- **Toda nota nueva debe incluir como mínimo:**
  - `tipo`: valor cerrado del perfil del vault (`comun` por defecto).
  - `created`: fecha de creación en formato ISO `YYYY-MM-DD`.
- **Fechas canónicas:** `created` y `updated` (`YYYY-MM-DD`).
- **Fechas legacy aceptadas temporalmente:** `fecha`, `fecha_creacion`, `fecha_actualizacion`.
  En notas existentes producen solo un aviso (`fecha_legacy`) para permitir migración gradual con
  `nota.py normalizar --write`; en notas nuevas se exige `created`.

## 2. `estado` vs `madurez`

- **`estado`** solo está permitido para tipos accionables declarados en
  `schema_base.estado_solo_para_tipos`: `tarea`, `proyecto` y `protocolo`.
- **Notas de conocimiento** (`zettel`, `tema`, `moc`, `recurso`, `libro`, etc.) **no llevan
  `estado`**: usan `madurez` (`semilla`, `brote`, `perenne`) cuando aporta valor.
- Si una nota antigua trae `estado: permanente`, `nota.py normalizar --write` lo migra
  automáticamente a `madurez: perenne`.

## 3. Claves prohibidas y tipos de Obsidian

- **Nunca uses** equivalentes en inglés ni variantes inconsistentes (`type`, `status`, `alias`,
  `date`, `tag`, `created_at`, `updated_at`) ni **claves con mayúsculas** (`Tipo`, `Estado`, etc.).
- Respeta `tipos_obsidian`:
  - `created`, `updated`, `fecha_limite` → fecha `YYYY-MM-DD`.
  - `tags`, `aliases`, `relacionados`, `cssclasses` → lista YAML (`- item` o `[a, b]`).
  - `publish` → booleano (`true` / `false`).

## 4. Plantillas

- Las plantillas llevan `tipo: plantilla` y `created: YYYY-MM-DD` (más `aplica_a` opcional), de
  modo que pasan `check_sistema.py --only plantillas` sin romper validadores.
- Para crear una nota nueva con garantías deterministas, prefiere:
  ```bash
  python .opencode/scripts/nota.py crear --vault <vault> --titulo "Título" --tipo zettel
  ```
- Antes de cerrar sesión o tras editar notas en lote:
  ```bash
  python .opencode/scripts/check_schema.py --all
  ```
