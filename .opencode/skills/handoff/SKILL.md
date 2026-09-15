---
name: handoff
description: Use when ending a long session or delegating a task between the orchestrator and a vault subagent - compacts the conversation into a handoff document with the vault contract, pending work and decisions. Redacts secrets; references artifacts by path.
---

# handoff — documento de transferencia

Compacta la conversación en un handoff para que un agente fresco (o un `vault-x` en otra sesión)
continúe sin perder contexto.

## Cuándo usar

- El orquestador delega una tarea a medias a un subagente y le pasa el contexto.
- Fin de una sesión larga en un vault: preservar estado para la próxima vez.
- Cambiar de vault a mitad de una tarea que cruza varios.

## Qué incluir

1. **Vault y contrato** — qué vault es, qué dice ya su `AGENTS.md` (por path, no copiado).
2. **Trabajo reciente** — qué se hizo, qué queda pendiente, decisiones tomadas y por qué.
3. **Ficheros clave** — rutas y qué cambió en cada una.
4. **Pendiente y cuidados** — zonas frágiles, notas a medias, sesiones sin commitear.

## Formato

```markdown
# Handoff — AAAA-MM-DD — vault: <nombre>

## Estado
- Vault: <carpeta> — contrato: <path al AGENTS.md>
- Objetivo de la tarea: <una línea>

## Hecho
1. <qué se hizo, con paths>

## Pendiente
- [ ] <qué queda>

## Decisiones de esta sesión
- <decisión> — <por qué>

## Para el siguiente agente
- Lee primero: <paths>
- Cuidado con: <fragilidad, nota a medias>
```

## Reglas

1. **Redacta secretos** — nunca API keys, passwords, tokens. Ni siquiera en un handoff temporal.
2. **Referencia por path** — no dupliques contenido de notas ni contratos; enlaza rutas.
3. **Sé conciso** — transferir contexto, no contar toda la historia.
4. **El handoff no entra al vault** — va al directorio temporal del sistema, o a una nota solo si
   el usuario lo pide explícitamente.
