---
name: harness-memory
description: "Trigger: memory.md, memoria transversal, decisión vigente, registrar acuerdo, rotar memoria, cómo recuerda el sistema. Ritual de los dos bloques de memory.md y memoria.py."
---

# harness-memory — ritual de la memoria transversal

[`memory.md`](../../../memory.md) (raíz) es la memoria entre sesiones para decisiones que cruzan
vaults o cambian *cómo trabajamos*. Detalle completo en
[`.opencode/rules/memoria.md`](../../rules/memoria.md).

## Dos bloques con contratos opuestos

1. **`## Decisiones vigentes`** *(editable y limpio)*: foto actual de las decisiones activas en
   una línea cada una. Es lo que se lee al arrancar sesión (carga condicional, `AGENTS.md` §2).
2. **`## Registro`** *(estrictamente append-only)*: historial cronológico inmutable. Nunca se
   editan ni se borran líneas pasadas; corregir es añadir una línea nueva citando la fecha previa.

### Formato exacto del Registro

```markdown
- [YYYY-MM-DD] tipo | resumen concreto y accionable
```

**Tipos cerrados:** `decision` · `acuerdo` · `harness` · `aprendizaje` · `pendiente` · `resuelto`.

## Reglas duras

1. **Quién escribe:** solo el orquestador (`obsidian`, o el agente activo en harnesses sin
   subagentes dedicados). Nunca los subagentes `vault-*`.
2. **Decisión tomada → escrita en la misma sesión.** Si afecta a una norma activa, actualiza
   **ambos** bloques (`Decisiones vigentes` + línea nueva en `Registro`).
3. **Frontera limpia:**
   - Conocimiento de dominio → `<vault>/`.
   - Actividad diaria del vault → `<vault>/log.md`.
   - Foco de la semana (máx. 3) → `CONTEXTO_ACTIVO.md`.
   - Tareas ejecutables → `TODO.md` o `<vault>/TODO.md`.
4. **Rotación sin pérdida (`memoria.py`):**
   ```bash
   python .opencode/scripts/memoria.py resumen
   python .opencode/scripts/memoria.py cola -n 15
   python .opencode/scripts/memoria.py rotar --mantener 25 --archivo _archivo/memoria --dry-run
   ```
   Al rotar, `## Decisiones vigentes` y la cola reciente se quedan en `memory.md`; las entradas
   antiguas se archivan en la carpeta configurada y se añade una línea `harness` de trazabilidad.
