import os

import httpx
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()


def _obtener_timeout() -> float:
    timeout = os.getenv("SCRAPER_TIMEOUT_SECONDS", "15")

    try:
        return float(timeout)
    except ValueError:
        return 15.0


def _limpiar_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup.find_all(
        ["nav", "header", "footer", "script", "style", "noscript", "aside"]
    ):
        tag.decompose()

    contenido_principal = soup.find("main") or soup.find("article") or soup.body or soup
    texto = contenido_principal.get_text(separator="\n", strip=True)

    lineas_limpias = []
    for linea in texto.splitlines():
        linea_normalizada = " ".join(linea.split()).strip()
        if linea_normalizada:
            lineas_limpias.append(linea_normalizada)

    return "\n".join(lineas_limpias)


async def extraer_vacante(url: str) -> dict:
    resultado = {
        "url": url,
        "texto_limpio": "",
        "exito": False,
        "error": None,
    }

    try:
        async with httpx.AsyncClient(
            timeout=_obtener_timeout(),
            follow_redirects=True,
        ) as client:
            response = await client.get(url)
    except httpx.TimeoutException:
        resultado["error"] = "Timeout al intentar descargar la vacante."
        return resultado
    except httpx.HTTPError as exc:
        resultado["error"] = f"Error HTTP al consultar la URL: {exc}"
        return resultado
    except Exception as exc:
        resultado["error"] = f"Error inesperado al extraer la vacante: {exc}"
        return resultado

    if response.status_code == 403:
        resultado["error"] = "Acceso denegado por la pagina de la vacante (403)."
        return resultado

    if response.status_code >= 400:
        resultado["error"] = (
            f"La pagina de la vacante respondio con status {response.status_code}."
        )
        return resultado

    texto_limpio = _limpiar_html(response.text)

    # Fallback Playwright: implementar si texto_limpio viene vacío en páginas JS-rendered
    if not texto_limpio:
        resultado["error"] = "No se pudo extraer texto util de la vacante."
        return resultado

    resultado["texto_limpio"] = texto_limpio
    resultado["exito"] = True
    return resultado
