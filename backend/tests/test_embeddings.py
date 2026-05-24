from pathlib import Path

from backend.core.embeddings import buscar_contexto, indexar_memoria
from backend.core.parser_md import parsear_memoria


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "memoria_ejemplo.md"


def test_indexar_y_buscar_contexto_persistiendo_en_disco(monkeypatch, tmp_path) -> None:
    chroma_path = tmp_path / "chroma_store"
    monkeypatch.setenv("CHROMA_PERSIST_DIRECTORY", str(chroma_path))

    chunks = parsear_memoria(str(FIXTURE_PATH))
    indexar_memoria(chunks)
    resultados = buscar_contexto("Busco experiencia con React y dashboards", n_resultados=2)

    assert chroma_path.exists()
    assert len(resultados) > 0
    assert set(resultados[0].keys()) == {"texto", "metadata"}
    assert set(resultados[0]["metadata"].keys()) == {
        "seccion",
        "puesto",
        "empresa",
        "fuente",
    }
    assert resultados[0]["metadata"]["fuente"] == "memoria_ejemplo.md"
