import json
from datetime import datetime, timezone
from pathlib import Path

from backend.core.embeddings import indexar_memoria
from backend.core.parser_md import parsear_memoria

FUENTES_MEMORIA = ("github", "obsidian")
MEMORIA_ROOT = Path(__file__).resolve().parents[2] / "memoria_laboral"


def _validar_fuente(fuente: str) -> str:
    fuente_normalizada = fuente.strip().lower()
    if fuente_normalizada not in FUENTES_MEMORIA:
        raise ValueError("La fuente de memoria no es valida.")
    return fuente_normalizada


def _directorio_usuario(usuario_id: int) -> Path:
    return MEMORIA_ROOT / f"usuario_{usuario_id}"


def _ruta_memoria(usuario_id: int, fuente: str) -> Path:
    return _directorio_usuario(usuario_id) / f"{fuente}_memoria_laboral.md"


def _ruta_estado(usuario_id: int) -> Path:
    return _directorio_usuario(usuario_id) / "estado.json"


def _leer_estado(usuario_id: int) -> dict:
    ruta_estado = _ruta_estado(usuario_id)
    if not ruta_estado.exists():
        return {"usuario_id": usuario_id, "fuentes": {}}

    return json.loads(ruta_estado.read_text(encoding="utf-8"))


def _guardar_estado(usuario_id: int, estado: dict) -> None:
    directorio = _directorio_usuario(usuario_id)
    directorio.mkdir(parents=True, exist_ok=True)
    _ruta_estado(usuario_id).write_text(
        json.dumps(estado, ensure_ascii=True, indent=2),
        encoding="utf-8",
    )


def _serializar_estado(usuario_id: int, estado: dict) -> dict:
    fuentes = []
    estado_fuentes = estado.get("fuentes", {})

    for fuente in FUENTES_MEMORIA:
        data = estado_fuentes.get(fuente, {})
        fuentes.append(
            {
                "nombre": fuente,
                "conectado": bool(data.get("conectado", False)),
                "updated_at": data.get("updated_at"),
            }
        )

    return {"usuario_id": usuario_id, "fuentes": fuentes}


def guardar_memoria(usuario_id: int, fuente: str, contenido_markdown: str) -> dict:
    fuente_normalizada = _validar_fuente(fuente)
    contenido = contenido_markdown.strip()

    if not contenido:
        raise ValueError("La memoria laboral no puede estar vacia.")

    directorio = _directorio_usuario(usuario_id)
    directorio.mkdir(parents=True, exist_ok=True)

    ruta_memoria = _ruta_memoria(usuario_id, fuente_normalizada)
    ruta_memoria.write_text(contenido, encoding="utf-8")

    chunks = parsear_memoria(str(ruta_memoria))
    chunks_indexables = []

    for index, chunk in enumerate(chunks):
        metadata = {
            **chunk["metadata"],
            "usuario_id": usuario_id,
            "origen": fuente_normalizada,
            "chunk_index": index,
        }
        chunks_indexables.append({"texto": chunk["texto"], "metadata": metadata})

    indexar_memoria(chunks_indexables)

    estado = _leer_estado(usuario_id)
    estado.setdefault("fuentes", {})
    estado["fuentes"][fuente_normalizada] = {
        "conectado": True,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    _guardar_estado(usuario_id, estado)

    return _serializar_estado(usuario_id, estado)


def obtener_estado_memoria(usuario_id: int) -> dict:
    estado = _leer_estado(usuario_id)
    return _serializar_estado(usuario_id, estado)
