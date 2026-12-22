import { spawnSync } from "node:child_process"
import { existsSync } from "node:fs"

/**
 * Núcleo testable del plugin `obsidian-guard` (OpenCode V2).
 *
 * Delega primero en `.agents/scripts/guard_pre_tool.py` (motor único con el esquema
 * YAML v3.0). Si Python falla, no responde o devuelve salida inválida, NO calla ni
 * abre las zonas protegidas: avisa por stderr y aplica `fallbackEvaluate` en proceso
 * (fail-closed para secretos, escritura por shell y git destructivo; degradación
 * segura sin colgar OpenCode en Windows para operaciones benignas).
 */
export const WATCHED_TOOLS = new Set([
  "read",
  "write",
  "edit",
  "bash",
  "shell",
  "read_file",
  "write_file",
  "edit_file",
])

const FILE_TOOLS = new Set([
  "read",
  "write",
  "edit",
  "read_file",
  "write_file",
  "edit_file",
])

const WRITE_TOOLS = new Set([
  "write",
  "edit",
  "write_file",
  "edit_file",
])

const PROTECTED_SEGMENTS = new Set(["_claves", "credentials", "_private", "_local", "_no-sync"])

const RE_SHELL_WRITE = /\b(?:Set-Content|Out-File|Add-Content|WriteAllText|WriteAllLines|tee)\b/i
const RE_SHELL_REDIRECT = /(?<![-=<>!&])>{1,2}(?![&=])\s*(?:"[^"\r\n]*\.(?:md|json|py|txt|ya?ml|env)"|'[^'\r\n]*\.(?:md|json|py|txt|ya?ml|env)'|[^\s"';|&<>]+\.(?:md|json|py|txt|ya?ml|env)(?=[\s;|&]|$))/i
const RE_CMD_ENV = /(?:^|[\s"'/\\=])\.env(?:\.[\w.-]+)?(?=$|[\s"'/\\;|&])/i
const RE_CMD_PROTECTED = /(?:^|[\s"'/\\=])(?:_claves|credentials|_private|_local|_no-sync)[/\\]/i
const RE_CMD_KEY = /[^\s"'/\\]+\.(?:key|pem)(?=$|[\s"'/\\;|&])/i
const RE_CMD_GIT_FORBIDDEN = /(?:\bgit\s+init\b|\bgit\s+push\b[^\r\n]*(?:--force(?:-with-lease)?|\s-f(?:\s|$)))/i

function normParts(rawPath) {
  const clean = String(rawPath || "")
    .normalize("NFC")
    .trim()
    .replace(/^["']|["']$/g, "")
    .replace(/\\/g, "/")
    .toLowerCase()
  const parts = clean.split("/").filter((s) => s && s !== ".")
  return { parts, name: parts[parts.length - 1] || "" }
}

export function fallbackEvaluate(tool, input = {}) {
  const args = input && typeof input === "object" ? input : {}

  if (FILE_TOOLS.has(tool)) {
    const rawPath =
      args.Path ||
      args.path ||
      args.filePath ||
      args.TargetFile ||
      args.AbsolutePath ||
      args.file_path ||
      ""
    if (typeof rawPath === "string" && rawPath.trim()) {
      const { parts, name } = normParts(rawPath)
      if (name === ".env" || name.startsWith(".env.") || name.endsWith(".env")) {
        return { decision: "deny", reason: "Bloqueado por obsidian.guard (fallback TS): acceso prohibido a .env." }
      }
      if (parts.some((p) => PROTECTED_SEGMENTS.has(p))) {
        return { decision: "deny", reason: "Bloqueado por obsidian.guard (fallback TS): acceso prohibido a carpeta protegida." }
      }
      if (WRITE_TOOLS.has(tool) && (name.endsWith(".key") || name.endsWith(".pem"))) {
        return { decision: "deny", reason: "Bloqueado por obsidian.guard (fallback TS): escritura prohibida en clave privada." }
      }
    }
    return { decision: "allow", fallback: true }
  }

  if (tool === "bash" || tool === "shell") {
    const cmd = String(args.CommandLine || args.command || "").normalize("NFC")
    if (cmd.trim()) {
      if (RE_SHELL_WRITE.test(cmd) || RE_SHELL_REDIRECT.test(cmd)) {
        return { decision: "deny", reason: "Bloqueado por obsidian.guard (fallback TS): escritura de ficheros vía shell prohibida." }
      }
      if (RE_CMD_ENV.test(cmd) || RE_CMD_PROTECTED.test(cmd) || RE_CMD_KEY.test(cmd)) {
        return { decision: "deny", reason: "Bloqueado por obsidian.guard (fallback TS): acceso a secretos desde consola prohibido." }
      }
      if (RE_CMD_GIT_FORBIDDEN.test(cmd)) {
        return { decision: "deny", reason: "Bloqueado por obsidian.guard (fallback TS): git init o git push --force prohibidos." }
      }
    }
    return { decision: "allow", fallback: true }
  }

  return { decision: "allow", fallback: true }
}

export function evaluateGuard({
  tool,
  input = {},
  root,
  script,
  py = process.platform === "win32" ? "python" : "python3",
  platform = process.platform,
  spawnSyncImpl = spawnSync,
  existsSyncImpl = existsSync,
  warn = (msg) => console.error(msg),
}) {
  const normTool = String(tool || "").toLowerCase()
  if (!WATCHED_TOOLS.has(normTool)) {
    return { decision: "allow" }
  }

  if (!script || !existsSyncImpl(script)) {
    warn(`[obsidian.guard] WARN: no se encontró guard_pre_tool.py (${script}); aplicando fallback TS.`)
    return fallbackEvaluate(normTool, input)
  }

  const payload = JSON.stringify({
    toolCall: {
      name: normTool,
      args: input ?? {},
    },
  })

  const opts = {
    input: payload,
    encoding: "utf-8",
    cwd: root,
    timeout: 8000,
    windowsHide: true,
  }

  let res = spawnSyncImpl(py, ["-B", script], opts)
  // En Windows, si `python` no está en PATH (ENOENT), reintenta con `py -3`.
  if (platform === "win32" && res?.error?.code === "ENOENT" && py === "python") {
    res = spawnSyncImpl("py", ["-3", "-B", script], opts)
  }

  if (res?.error || res?.status !== 0 || !res?.stdout) {
    const detalle = res?.error?.message || `status=${res?.status}` || "sin stdout"
    warn(`[obsidian.guard] WARN: guard_pre_tool.py falló (${detalle}); aplicando fallback TS.`)
    return fallbackEvaluate(normTool, input)
  }

  try {
    const verdict = JSON.parse(String(res.stdout).trim())
    if (verdict && typeof verdict === "object" && typeof verdict.decision === "string") {
      return verdict
    }
  } catch {
    // continúa al fallback
  }

  warn("[obsidian.guard] WARN: salida JSON inválida de guard_pre_tool.py; aplicando fallback TS.")
  return fallbackEvaluate(normTool, input)
}
