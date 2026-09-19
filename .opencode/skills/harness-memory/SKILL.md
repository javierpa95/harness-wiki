---
name: harness-memory
description: Trigger al arrancar sesión, antes de tomar o proponer una decisión transversal, al completar el onboarding, o cuando alguien pregunte cómo recuerda el sistema. Cómo funciona memory.md, el ritual que la mantiene viva y por qué hay que tratarla como frágil.
---

# harness-memory — la memoria del sistema

`memory.md` (raíz) es la memoria transversal: decisiones que cruzan vaults y acuerdos de cómo
trabajamos. Es lo único que permite que el sistema **recuerde entre sesiones** — sin ella, cada
arranque es amnesia y las decisiones se vuelven a discutir desde cero.

## Cómo funciona

- **Append-only**: una entrada por evento, con fecha, en el formato del contrato. El pasado no
  se edita ni se borra: corregir es escribir una entrada nueva que lo corrige explícitamente.
- **Quién escribe**: solo el orquestador (`obsidian`). Los subagentes no la tocan.
- **Qué entra**: decisiones transversales (harness, proceso, reglas nuevas, acuerdos). El
  conocimiento de un dominio va a su vault, no aquí.
- **Qué NO es**: no es un diario de actividad (eso es `log.md` de cada vault) ni base de datos
  buscable — es un registro corto de acuerdos que se lee entero.

## Por qué es frágil (trátala como frágil)

1. **Es convención, no mecanismo.** Nadie fuerza que se escriba: si una decisión transversal se
   toma sin registrarla, para el futuro **no existió**.
2. **Solo sirve si se lee.** Un registro que nadie abre es decorativo. Por eso el arranque de
   sesión incluye leerla, antes de actuar.
3. **Deriva.** Una entrada vieja puede contradecir la realidad actual. Gana la realidad: se
   registra la corrección como entrada nueva y se arregla la doc que miente (`harness-auditor`
   si hace falta).
4. **Un solo fichero.** Su única copia de seguridad es git. Sin repo, sin memoria.

## El ritual (reglas duras)

1. **Decisión transversal tomada → entrada AHORA**, en la misma sesión. "Luego lo anoto" = no
   lo anotas.
2. **Arranque de sesión → leer `memory.md`** junto a `index.md` y `AGENTS.md`, antes de
   decidir nada. Lo ya decidido no se re-decide: se aplica.
3. **Corregir → entrada nueva** que cite qué corrige. Nunca editar el historial.
4. **Onboarding completado → primera entrada** = checklist de setup (guion en
   `harness-guide/references/primer-uso.md`).

## References

- `memory.md` (raíz) — el registro.
- `AGENTS.md` §6 — la regla del contrato.
- Skill `harness-guide` — dónde nace la primera entrada (onboarding).
