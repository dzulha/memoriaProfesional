from fastapi import APIRouter, HTTPException, status

from backend.core.scraper import extraer_vacante
from backend.schemas.vacante import VacanteAnalizarRequest, VacanteAnalizarResponse

router = APIRouter()


@router.post(
    "/vacante/analizar",
    response_model=VacanteAnalizarResponse,
    status_code=status.HTTP_200_OK,
)
async def analizar_vacante(payload: VacanteAnalizarRequest) -> VacanteAnalizarResponse:
    """Extrae y limpia el texto principal de una vacante a partir de su URL."""
    resultado = await extraer_vacante(str(payload.url))

    if not resultado["exito"]:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=resultado["error"] or "No se pudo analizar la vacante.",
        )

    return VacanteAnalizarResponse(
        texto_limpio=resultado["texto_limpio"],
        url=resultado["url"],
        exito=resultado["exito"],
    )
