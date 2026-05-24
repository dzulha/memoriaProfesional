from fastapi import APIRouter, HTTPException, status

from backend.core.memoria_laboral import guardar_memoria, obtener_estado_memoria
from backend.schemas.memoria import MemoriaEstadoResponse, MemoriaGuardarRequest

router = APIRouter()


@router.post(
    "/usuario/memoria",
    response_model=MemoriaEstadoResponse,
    status_code=status.HTTP_200_OK,
)
async def conectar_memoria(payload: MemoriaGuardarRequest) -> MemoriaEstadoResponse:
    """Guarda la memoria laboral del usuario, la parsea y la indexa en ChromaDB."""
    try:
        estado = guardar_memoria(
            usuario_id=payload.usuario_id,
            fuente=payload.fuente,
            contenido_markdown=payload.contenido_markdown,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"No se pudo conectar la memoria laboral: {exc}",
        ) from exc

    return MemoriaEstadoResponse.model_validate(estado)


@router.get(
    "/usuario/{usuario_id}/memoria",
    response_model=MemoriaEstadoResponse,
    status_code=status.HTTP_200_OK,
)
async def obtener_memoria(usuario_id: int) -> MemoriaEstadoResponse:
    """Retorna el estado actual de las fuentes de memoria laboral del usuario."""
    estado = obtener_estado_memoria(usuario_id)
    return MemoriaEstadoResponse.model_validate(estado)
