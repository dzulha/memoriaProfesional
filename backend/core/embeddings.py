import hashlib
import json
import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv

COLECCION_MEMORIA = "memoria_laboral"

load_dotenv()


def _obtener_directorio_persistencia() -> Path:
    persist_directory = os.getenv("CHROMA_PERSIST_DIRECTORY")

    if not persist_directory:
        raise RuntimeError("CHROMA_PERSIST_DIRECTORY no esta configurada.")

    ruta = Path(persist_directory)
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta


def _obtener_cliente() -> chromadb.PersistentClient:
    ruta = _obtener_directorio_persistencia()
    return chromadb.PersistentClient(path=str(ruta))


def _obtener_coleccion():
    cliente = _obtener_cliente()
    return cliente.get_or_create_collection(name=COLECCION_MEMORIA)


def _generar_chunk_id(chunk: dict) -> str:
    metadata = chunk["metadata"]
    usuario_id = metadata.get("usuario_id")
    origen = metadata.get("origen")
    chunk_index = metadata.get("chunk_index")

    if usuario_id is not None and origen and chunk_index is not None:
        return f"usuario-{usuario_id}:{origen}:{chunk_index}"

    payload = {
        "texto": chunk["texto"],
        "metadata": metadata,
    }
    contenido = json.dumps(payload, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()


def indexar_memoria(chunks: list[dict]) -> None:
    if not chunks:
        return

    coleccion = _obtener_coleccion()
    primer_metadata = chunks[0]["metadata"]
    usuario_id = primer_metadata.get("usuario_id")
    origen = primer_metadata.get("origen")

    if usuario_id is not None and origen:
        coleccion.delete(where={"$and": [{"usuario_id": usuario_id}, {"origen": origen}]})

    ids = [_generar_chunk_id(chunk) for chunk in chunks]
    documentos = [chunk["texto"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    coleccion.upsert(
        ids=ids,
        documents=documentos,
        metadatas=metadatas,
    )


def buscar_contexto(query: str, n_resultados: int = 5) -> list[dict]:
    coleccion = _obtener_coleccion()
    resultados = coleccion.query(query_texts=[query], n_results=n_resultados)

    documentos = resultados.get("documents", [[]])[0]
    metadatas = resultados.get("metadatas", [[]])[0]

    return [
        {
            "texto": documento,
            "metadata": metadata,
        }
        for documento, metadata in zip(documentos, metadatas)
    ]
