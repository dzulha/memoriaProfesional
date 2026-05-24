import tempfile
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.core.pdf_generator import generar_pdf
from backend.core.rag import generar_cv
from backend.core.scraper import extraer_vacante
from backend.models.database import get_db
from backend.models.postulacion import Postulacion
from backend.models.usuario import Usuario
from backend.schemas.cv import CvGenerarRequest, CvGenerarResponse

router = APIRouter()


def _extraer_titulo_vacante(texto_limpio: str) -> str:
    for linea in texto_limpio.splitlines():
        texto = linea.strip()
        if texto:
            return texto[:255]

    return ""


@router.post(
    "/cv/generar",
    response_model=CvGenerarResponse,
    status_code=status.HTTP_201_CREATED,
)
async def crear_cv(
    payload: CvGenerarRequest,
    db: Session = Depends(get_db),
) -> CvGenerarResponse:
    """Genera un CV adaptado desde una vacante y guarda la postulacion en la base de datos."""
    usuario = db.get(Usuario, payload.usuario_id)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado.",
        )

    resultado_scraper = await extraer_vacante(str(payload.url_vacante))
    if not resultado_scraper["exito"]:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=resultado_scraper["error"] or "No se pudo extraer la vacante.",
        )

    try:
        resultado_cv = await generar_cv(
            texto_vacante=resultado_scraper["texto_limpio"],
            usuario_id=payload.usuario_id,
        )
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error al generar el CV: {exc}",
        ) from exc

    postulacion = Postulacion(
        usuario_id=payload.usuario_id,
        url_vacante=str(payload.url_vacante),
        titulo_vacante=_extraer_titulo_vacante(resultado_scraper["texto_limpio"]),
        empresa="",
        cv_generado=resultado_cv["cv_markdown"],
    )

    try:
        db.add(postulacion)
        db.commit()
        db.refresh(postulacion)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"No se pudo guardar la postulacion: {exc}",
        ) from exc

    return CvGenerarResponse(
        cv_markdown=resultado_cv["cv_markdown"],
        postulacion_id=postulacion.id,
    )


@router.get("/cv/{postulacion_id}/pdf", status_code=status.HTTP_200_OK)
async def descargar_pdf(
    postulacion_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> FileResponse:
    """Genera y devuelve el PDF asociado a una postulacion guardada."""
    postulacion = db.get(Postulacion, postulacion_id)
    if postulacion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Postulacion no encontrada.",
        )

    try:
        pdf_bytes = generar_pdf(
            cv_markdown=postulacion.cv_generado,
            nombre_archivo=f"cv_postulacion_{postulacion.id}.pdf",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"No se pudo generar el PDF: {exc}",
        ) from exc

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(pdf_bytes)
        ruta_pdf = Path(temp_file.name)

    background_tasks.add_task(ruta_pdf.unlink, True)

    return FileResponse(
        path=str(ruta_pdf),
        media_type="application/pdf",
        filename=f"cv_postulacion_{postulacion.id}.pdf",
    )
