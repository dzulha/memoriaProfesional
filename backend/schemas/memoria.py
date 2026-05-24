from datetime import datetime

from pydantic import BaseModel, ConfigDict


class FuenteMemoriaEstado(BaseModel):
    nombre: str
    conectado: bool
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class MemoriaGuardarRequest(BaseModel):
    usuario_id: int
    fuente: str
    contenido_markdown: str


class MemoriaEstadoResponse(BaseModel):
    usuario_id: int
    fuentes: list[FuenteMemoriaEstado]
