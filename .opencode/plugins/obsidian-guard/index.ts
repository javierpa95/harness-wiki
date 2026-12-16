import { Plugin } from "@opencode/plugin"
import { existsSync } from "node:fs"
import { dirname, resolve } from "node:path"
import { fileURLToPath } from "node:url"
import { WATCHED_TOOLS, evaluateGuard } from "./guard.mjs"

/**
 * obsidian-guard — Plugin de servidor OpenCode V2.
 *
 * Cierra el hueco de ejecución en el runtime principal: delega las comprobaciones
 * deterministas (secretos, escritura vía shell, git peligroso y esquema YAML v3.0
 * en notas nuevas y ediciones parciales) al motor único `.agents/scripts/guard_pre_tool.py`.
 * Si Python falla o no responde, `guard.mjs` aplica su fallback fail-closed.
 */
const PLUGIN_DIR = dirname(fileURLToPath(import.meta.url))
const REL_GUARD = [".agents", "scripts", "guard_pre_tool.py"]

function resolveGuardScript(root: string): string {
  const fromRoot = resolve(root, ...REL_GUARD)
  if (existsSync(fromRoot)) return fromRoot
  return resolve(PLUGIN_DIR, "..", "..", "..", ...REL_GUARD)
}

export default Plugin.define({
  id: "obsidian.guard",
  async setup(ctx) {
    const root = ctx.location?.directory || process.cwd()
    const script = resolveGuardScript(root)
    const py = process.platform === "win32" ? "python" : "python3"

    await ctx.tool.hook("execute.before", (event) => {
      const tool = String(event.tool || "").toLowerCase()
      if (!WATCHED_TOOLS.has(tool)) return

      const verdict = evaluateGuard({
        tool,
        input: event.input ?? {},
        root,
        script,
        py,
      })

      if (verdict.decision === "deny") {
        throw new Error(verdict.reason || `Bloqueado por obsidian.guard (${tool})`)
      }
    })
  },
})
