#!/usr/bin/env python3
"""
_esquema.py — Motor único compartido del esquema YAML v3.0.

Lo usan check_schema.py, nota.py, check_sistema.py y guard_pre_tool.py.
Lee exclusivamente config.json (raíz). Solo stdlib, sin PyYAML.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent.parent.parent

SKIP_DIRS = {
    ".obsidian",
    ".git",
    ".trash",
    ".opencode",
    ".agents",
    ".stfolder",
    ".stversions",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "_local",
    "_no-sync",
    "_artefactos",
    "_archivo",
}

# Ficheros de infraestructura del harness: no requieren YAML de nota de contenido.
INFRA_NAMES = {
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "ROADMAP.md",
    "index.md",
    "log.md",
    "memory.md",
    "relaciones.md",
    "CAPTURA.md",
    "CONTEXTO_ACTIVO.md",
    "TODO.md",
}

RE_FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RE_KEY = re.compile(r"^([A-Za-z0-9_ÁÉÍÓÚáéíóúÑñü-]+?):\s*(.*)$")


def cargar_config(raiz: Path = RAIZ) -> dict[str, Any]:
    """Carga config.json desde la raíz indicada."""
    return json.loads((raiz / "config.json").read_text(encoding="utf-8"))


def vaults_de_la_raiz(raiz: Path = RAIZ) -> list[Path]:
    """Devuelve las carpetas de primer nivel que actúan como vaults (contienen AGENTS.md)."""
    vaults: list[Path] = []
    for d in sorted(raiz.iterdir()):
        if not d.is_dir():
            continue
        if d.name.startswith(".") or d.name in SKIP_DIRS:
            continue
        if (d / "AGENTS.md").is_file():
            vaults.append(d)
    return vaults


def perfil_de_vault(cfg: dict[str, Any], vault_name: str | None = None) -> dict[str, Any]:
    """Resuelve el perfil efectivo de un vault combinando comun + override si existe."""
    comun = cfg.get("comun", {})
    perfil_nombre = "comun"
    if vault_name:
        perfil_nombre = cfg.get("vaults", {}).get(vault_name, "comun")
    if perfil_nombre == "comun" or perfil_nombre not in cfg:
        return {
            "nombre": "comun",
            "tipos": list(comun.get("tipos", [])),
            "estados": list(comun.get("estados", [])),
            "valores_cerrados": {
                k: list(v) for k, v in comun.get("valores_cerrados", {}).items()
            },
            "campos_por_tipo": {
                k: list(v) for k, v in comun.get("campos_por_tipo", {}).items()
            },
        }

    extra = cfg[perfil_nombre]
    tipos = list(dict.fromkeys(list(comun.get("tipos", [])) + list(extra.get("tipos", []))))
    estados = list(
        dict.fromkeys(list(comun.get("estados", [])) + list(extra.get("estados", [])))
    )
    valores = {k: list(v) for k, v in comun.get("valores_cerrados", {}).items()}
    for k, v in extra.get("valores_cerrados", {}).items():
        valores[k] = list(dict.fromkeys(valores.get(k, []) + list(v)))
    campos = {k: list(v) for k, v in comun.get("campos_por_tipo", {}).items()}
    for k, v in extra.get("campos_por_tipo", {}).items():
        campos[k] = list(dict.fromkeys(campos.get(k, []) + list(v)))
    return {
        "nombre": perfil_nombre,
        "tipos": tipos,
        "estados": estados,
        "valores_cerrados": valores,
        "campos_por_tipo": campos,
    }


def es_exenta(path: Path, vault_root: Path | None = None) -> bool:
    """True si la nota es de infraestructura o vive en carpetas excluidas."""
    if path.name in INFRA_NAMES:
        return True
    parts = path.relative_to(vault_root).parts if vault_root else path.parts
    for parte in parts[:-1]:
        if parte in SKIP_DIRS or parte.startswith("."):
            return True
    return False


def _limpiar_escalar(raw: str) -> Any:
    val = raw.strip()
    if val == "":
        return ""
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [item.strip().strip('"').strip("'") for item in inner.split(",") if item.strip()]
    if (val.startswith('"') and val.endswith('"')) or (
        val.startswith("'") and val.endswith("'")
    ):
        return val[1:-1]
    low = val.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    return val


def parse_frontmatter(texto: str) -> tuple[dict[str, Any] | None, str, str | None]:
    """
    Parsea frontmatter YAML sencillo.
    Devuelve (datos|None, cuerpo_sin_frontmatter, error|None).
    """
    if texto.startswith("\ufeff"):
        texto = texto[1:]
    norm = texto.replace("\r\n", "\n")
    if not norm.startswith("---\n") and norm.strip() != "---":
        return None, norm, "sin frontmatter"
    fin = norm.find("\n---", 3)
    if fin == -1:
        return None, norm, "frontmatter incompleto"

    bloque = norm[4:fin]
    resto_inicio = fin + 4
    if resto_inicio < len(norm) and norm[resto_inicio] == "\n":
        resto_inicio += 1
    cuerpo = norm[resto_inicio:]

    datos: dict[str, Any] = {}
    clave_actual: str | None = None
    for linea in bloque.splitlines():
        stripped = linea.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m_item = re.match(r"^\s*-\s*(.*)$", linea)
        if m_item and clave_actual is not None:
            if not isinstance(datos.get(clave_actual), list):
                datos[clave_actual] = []
            item_val = m_item.group(1).strip().strip('"').strip("'")
            if item_val:
                datos[clave_actual].append(item_val)
            continue
        if linea.startswith((" ", "\t")):
            continue
        m_key = RE_KEY.match(linea)
        if not m_key:
            return None, cuerpo, f"linea YAML invalida: {linea}"
        clave = m_key.group(1).strip()
        raw_val = m_key.group(2).strip()
        clave_actual = clave
        if raw_val == "":
            datos[clave] = []
        else:
            datos[clave] = _limpiar_escalar(raw_val)

    return datos, cuerpo, None


def _formatear_escalar(val: Any) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    s = str(val)
    if any(ch in s for ch in (":", "#", "[", "]")) or s.startswith(("-", " ")) or s.endswith(" "):
        escaped = s.replace('"', '\\"')
        return f'"{escaped}"'
    return s


def render_frontmatter(datos: dict[str, Any]) -> str:
    """Serializa un dict plano (escalares y listas) a bloque YAML limpio."""
    lineas = ["---"]
    for clave, valor in datos.items():
        if isinstance(valor, list):
            if not valor:
                lineas.append(f"{clave}: []")
            else:
                lineas.append(f"{clave}:")
                for item in valor:
                    lineas.append(f"  - {_formatear_escalar(item)}")
        else:
            lineas.append(f"{clave}: {_formatear_escalar(valor)}")
    lineas.append("---")
    return "\n".join(lineas) + "\n"


def _es_fecha_valida(val: Any) -> bool:
    return isinstance(val, str) and bool(RE_FECHA.match(val.strip()))


def validar_datos(
    datos: dict[str, Any],
    cfg: dict[str, Any],
    vault_name: str | None = None,
    es_nueva: bool = False,
) -> dict[str, list[dict[str, str]]]:
    """
    Valida un dict de frontmatter contra config.json v3.0.
    Devuelve {"errores": [...], "avisos": [...]}.
    """
    base = cfg.get("schema_base", {})
    perfil = perfil_de_vault(cfg, vault_name)
    tipos_ok = set(perfil["tipos"])
    estados_ok = set(perfil["estados"])
    valores_cerrados = perfil["valores_cerrados"]
    estado_permitido_en = set(base.get("estado_solo_para_tipos", ["tarea", "proyecto", "protocolo"]))
    prohibidas = set(base.get("claves_prohibidas", []))
    fechas_legacy = set(base.get("fechas_legacy_aceptadas", []))
    tipos_obsidian = base.get("tipos_obsidian", {})

    errores: list[dict[str, str]] = []
    avisos: list[dict[str, str]] = []

    # 1. Claves prohibidas y mayúsculas
    for clave in datos:
        if clave in prohibidas:
            errores.append({
                "codigo": "clave_prohibida",
                "campo": clave,
                "detalle": f"clave prohibida '{clave}'",
            })
        elif any(c.isupper() for c in clave):
            errores.append({
                "codigo": "clave_mayuscula",
                "campo": clave,
                "detalle": f"clave con mayúsculas '{clave}' (usar minúsculas)",
            })

    # 2. Campo tipo
    tipo = datos.get("tipo")
    if isinstance(tipo, list):
        tipo = tipo[0] if tipo else None
    if not tipo:
        errores.append({"codigo": "sin_tipo", "campo": "tipo", "detalle": "falta campo 'tipo'"})
    elif tipo not in tipos_ok:
        errores.append({
            "codigo": "tipo_invalido",
            "campo": "tipo",
            "detalle": f"tipo '{tipo}' no está en config.json ({perfil['nombre']})",
        })

    # 3. Fechas: created requerido (aceptando legacy como aviso en notas existentes)
    tiene_created = bool(datos.get("created"))
    legacy_presentes = [k for k in fechas_legacy if datos.get(k)]
    if not tiene_created:
        if legacy_presentes and not es_nueva:
            avisos.append({
                "codigo": "fecha_legacy",
                "campo": legacy_presentes[0],
                "detalle": f"usa fecha legacy '{legacy_presentes[0]}' en lugar de 'created'",
            })
        else:
            errores.append({
                "codigo": "sin_created",
                "campo": "created",
                "detalle": "falta campo obligatorio 'created' (YYYY-MM-DD)",
            })
    elif legacy_presentes:
        avisos.append({
            "codigo": "fecha_legacy",
            "campo": legacy_presentes[0],
            "detalle": f"contiene campo legacy '{legacy_presentes[0]}' junto a 'created'",
        })

    # 4. Regla estado_solo_para_tipos + valores de estado
    estado = datos.get("estado")
    if isinstance(estado, list):
        estado = estado[0] if estado else None
    if estado:
        if tipo and tipo not in estado_permitido_en:
            errores.append({
                "codigo": "estado_no_permitido",
                "campo": "estado",
                "detalle": (
                    f"'estado' solo permitido para {sorted(estado_permitido_en)}; "
                    f"para tipo '{tipo}' usa 'madurez' si aplica"
                ),
            })
        elif estado not in estados_ok:
            errores.append({
                "codigo": "estado_invalido",
                "campo": "estado",
                "detalle": f"estado '{estado}' no está en config.json",
            })

    # 5. Valores cerrados (madurez, prioridad, rol, relacion, etc.)
    for campo, permitidos in valores_cerrados.items():
        if campo not in datos:
            continue
        val = datos[campo]
        if val in ("", [], None):
            continue
        vals = val if isinstance(val, list) else [val]
        for v in vals:
            if str(v) not in permitidos:
                errores.append({
                    "codigo": "valor_cerrado_invalido",
                    "campo": campo,
                    "detalle": f"{campo}: '{v}' no está en {permitidos}",
                })

    # 6. Tipos de Obsidian (date, list, boolean)
    for campo, tipo_obs in tipos_obsidian.items():
        if campo not in datos:
            continue
        val = datos[campo]
        if val in ("", None):
            continue
        if tipo_obs == "date":
            if not _es_fecha_valida(val):
                errores.append({
                    "codigo": "fecha_invalida",
                    "campo": campo,
                    "detalle": f"{campo}: '{val}' debe tener formato YYYY-MM-DD",
                })
        elif tipo_obs == "list":
            if not isinstance(val, list):
                errores.append({
                    "codigo": "tipo_lista_invalido",
                    "campo": campo,
                    "detalle": f"{campo} debe ser lista YAML",
                })
        elif tipo_obs == "boolean":
            if not isinstance(val, bool):
                errores.append({
                    "codigo": "tipo_booleano_invalido",
                    "campo": campo,
                    "detalle": f"{campo} debe ser booleano (true/false)",
                })

    return {"errores": errores, "avisos": avisos}


def validar_texto(
    texto: str,
    cfg: dict[str, Any],
    vault_name: str | None = None,
    es_nueva: bool = False,
) -> dict[str, Any]:
    """Parsea y valida el texto completo de una nota Markdown."""
    datos, _, err = parse_frontmatter(texto)
    if datos is None:
        codigo = "sin_frontmatter" if err == "sin frontmatter" else "yaml_roto"
        return {
            "datos": None,
            "errores": [{"codigo": codigo, "campo": "", "detalle": err or "yaml roto"}],
            "avisos": [],
        }
    res = validar_datos(datos, cfg, vault_name=vault_name, es_nueva=es_nueva)
    return {"datos": datos, "errores": res["errores"], "avisos": res["avisos"]}


def normalizar_datos(
    datos: dict[str, Any],
    cfg: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    """
    Aplica migraciones seguras definidas en config.json (alias, tipos EN, madurez, listas).
    Devuelve (nuevo_dict, lista_cambios).
    """
    base = cfg.get("schema_base", {})
    mig_alias = base.get("migracion_alias", {})
    mig_tipos = base.get("migracion_tipos_en", {})
    mig_madurez = base.get("migracion_madurez", {})
    estado_permitido_en = set(base.get("estado_solo_para_tipos", ["tarea", "proyecto", "protocolo"]))
    tipos_obsidian = base.get("tipos_obsidian", {})

    nuevo: dict[str, Any] = {}
    cambios: list[str] = []

    for clave, valor in datos.items():
        destino = clave
        low = clave.lower()
        if clave in mig_alias:
            destino = mig_alias[clave]
            cambios.append(f"renombrar '{clave}' -> '{destino}'")
        elif low in mig_alias:
            destino = mig_alias[low]
            cambios.append(f"renombrar '{clave}' -> '{destino}'")
        elif low != clave:
            destino = low
            cambios.append(f"minúsculas '{clave}' -> '{destino}'")

        if destino in nuevo and nuevo[destino] not in ("", [], None):
            cambios.append(f"omitir duplicado '{clave}' (ya existe '{destino}')")
            continue
        nuevo[destino] = valor

    # Migrar tipo desde inglés si aplica
    tipo = nuevo.get("tipo")
    if isinstance(tipo, str) and tipo.lower() in mig_tipos:
        nuevo_tipo = mig_tipos[tipo.lower()]
        if nuevo_tipo != tipo:
            cambios.append(f"tipo '{tipo}' -> '{nuevo_tipo}'")
            nuevo["tipo"] = nuevo_tipo

    # Migrar estado -> madurez en tipos de conocimiento
    tipo_actual = nuevo.get("tipo")
    if (
        isinstance(tipo_actual, str)
        and tipo_actual not in estado_permitido_en
        and "estado" in nuevo
    ):
        est = str(nuevo["estado"]).strip().lower()
        if est in mig_madurez:
            mad = mig_madurez[est]
            nuevo.pop("estado")
            if not nuevo.get("madurez"):
                nuevo["madurez"] = mad
            cambios.append(f"estado '{est}' -> madurez '{mad}'")

    # Normalizar valor de madurez si usa sinónimo
    if isinstance(nuevo.get("madurez"), str):
        m_low = nuevo["madurez"].strip().lower()
        if m_low in mig_madurez and mig_madurez[m_low] != nuevo["madurez"]:
            cambios.append(f"madurez '{nuevo['madurez']}' -> '{mig_madurez[m_low]}'")
            nuevo["madurez"] = mig_madurez[m_low]

    # Normalizar escalares que deben ser listas según tipos_obsidian
    for campo, tipo_obs in tipos_obsidian.items():
        if tipo_obs == "list" and campo in nuevo and isinstance(nuevo[campo], str):
            val = nuevo[campo].strip()
            nuevo[campo] = [x.strip() for x in val.split(",") if x.strip()] if val else []
            cambios.append(f"convertir '{campo}' a lista YAML")

    return nuevo, cambios
