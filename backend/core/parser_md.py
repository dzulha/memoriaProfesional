from pathlib import Path


def _normalizar_heading(linea: str, prefijo: str) -> str:
    return linea[len(prefijo) :].strip()


def _extraer_puesto_empresa(heading: str) -> tuple[str, str]:
    separadores = (" | ", " - ", " — ", " – ", " @ ")

    for separador in separadores:
        if separador in heading:
            puesto, empresa = heading.split(separador, maxsplit=1)
            return puesto.strip(), empresa.strip()

    return "", ""


def _construir_chunk(
    heading_h2: str,
    contenido: list[str],
    seccion: str,
    fuente: str,
) -> dict:
    puesto, empresa = _extraer_puesto_empresa(heading_h2)
    texto_partes = [f"## {heading_h2}"]

    if contenido:
        texto_partes.append("\n".join(contenido).strip())

    return {
        "texto": "\n".join(parte for parte in texto_partes if parte).strip(),
        "metadata": {
            "seccion": seccion,
            "puesto": puesto,
            "empresa": empresa,
            "fuente": fuente,
        },
    }


def parsear_memoria(ruta_archivo: str) -> list[dict]:
    ruta = Path(ruta_archivo)
    lineas = ruta.read_text(encoding="utf-8").splitlines()

    chunks: list[dict] = []
    seccion_actual = ""
    heading_actual = ""
    contenido_actual: list[str] = []

    for linea in lineas:
        if linea.startswith("# ") and not linea.startswith("## "):
            if heading_actual:
                chunks.append(
                    _construir_chunk(
                        heading_h2=heading_actual,
                        contenido=contenido_actual,
                        seccion=seccion_actual,
                        fuente=ruta.name,
                    )
                )
                heading_actual = ""
                contenido_actual = []

            seccion_actual = _normalizar_heading(linea, "# ")
            continue

        if linea.startswith("## "):
            if heading_actual:
                chunks.append(
                    _construir_chunk(
                        heading_h2=heading_actual,
                        contenido=contenido_actual,
                        seccion=seccion_actual,
                        fuente=ruta.name,
                    )
                )

            heading_actual = _normalizar_heading(linea, "## ")
            contenido_actual = []
            continue

        if heading_actual:
            contenido_actual.append(linea)

    if heading_actual:
        chunks.append(
            _construir_chunk(
                heading_h2=heading_actual,
                contenido=contenido_actual,
                seccion=seccion_actual,
                fuente=ruta.name,
            )
        )

    return chunks
