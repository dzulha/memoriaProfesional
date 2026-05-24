import re
from pathlib import Path

from markdown import markdown
from weasyprint import HTML


def _envolver_secciones(html_cv: str) -> str:
    partes = re.split(r"(<h2>.*?</h2>)", html_cv, flags=re.DOTALL)

    if len(partes) == 1:
        return f'<section class="cv-section">{html_cv}</section>'

    encabezado = partes[0].strip()
    secciones = []

    if encabezado:
        secciones.append(f'<section class="cv-header-block">{encabezado}</section>')

    for index in range(1, len(partes), 2):
        titulo = partes[index]
        contenido = partes[index + 1].strip() if index + 1 < len(partes) else ""
        secciones.append(
            '<section class="cv-section">'
            f"{titulo}"
            f"{contenido}"
            "</section>"
        )

    return "\n".join(secciones)


def _renderizar_template(contenido_html: str, nombre_archivo: str) -> str:
    ruta_template = Path(__file__).parent / "templates" / "cv_template.html"
    template = ruta_template.read_text(encoding="utf-8")
    documento = template.replace("{{ contenido_cv }}", contenido_html)
    return documento.replace("{{ titulo_documento }}", nombre_archivo)


def generar_pdf(cv_markdown: str, nombre_archivo: str) -> bytes:
    html_cv = markdown(cv_markdown, extensions=["extra", "sane_lists"])
    contenido_html = _envolver_secciones(html_cv)
    documento_html = _renderizar_template(contenido_html, nombre_archivo)

    return HTML(string=documento_html, base_url=str(Path(__file__).parent)).write_pdf()
