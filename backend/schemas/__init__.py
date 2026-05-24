from backend.schemas.cv import CvGenerarRequest, CvGenerarResponse
from backend.schemas.memoria import (
    FuenteMemoriaEstado,
    MemoriaEstadoResponse,
    MemoriaGuardarRequest,
)
from backend.schemas.postulacion import PostulacionCreate, PostulacionOut
from backend.schemas.usuario import UsuarioCreate, UsuarioOut
from backend.schemas.vacante import VacanteAnalizarRequest, VacanteAnalizarResponse

__all__ = [
    "CvGenerarRequest",
    "CvGenerarResponse",
    "FuenteMemoriaEstado",
    "MemoriaEstadoResponse",
    "MemoriaGuardarRequest",
    "PostulacionCreate",
    "PostulacionOut",
    "UsuarioCreate",
    "UsuarioOut",
    "VacanteAnalizarRequest",
    "VacanteAnalizarResponse",
]
