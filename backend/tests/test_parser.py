from pathlib import Path

from backend.core.parser_md import parsear_memoria


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "memoria_ejemplo.md"


def test_parsear_memoria_crea_chunks_por_heading_h2() -> None:
    chunks = parsear_memoria(str(FIXTURE_PATH))

    assert len(chunks) == 4
    assert chunks[0]["metadata"] == {
        "seccion": "Experiencia Laboral",
        "puesto": "Senior Frontend Engineer",
        "empresa": "Acme Labs",
        "fuente": "memoria_ejemplo.md",
    }
    assert "Lidere la migracion de un dashboard interno a React." in chunks[0]["texto"]
    assert "Mejore el tiempo de carga en un 32 por ciento." in chunks[0]["texto"]


def test_parsear_memoria_deja_metadata_vacia_si_no_identifica_puesto_y_empresa() -> None:
    chunks = parsear_memoria(str(FIXTURE_PATH))
    chunk_habilidades = chunks[3]

    assert chunk_habilidades["metadata"] == {
        "seccion": "Habilidades",
        "puesto": "",
        "empresa": "",
        "fuente": "memoria_ejemplo.md",
    }
    assert chunk_habilidades["texto"].startswith("## Stack principal")
