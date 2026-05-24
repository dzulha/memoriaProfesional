from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PostulacionCreate(BaseModel):
    usuario_id: int
    url_vacante: str
    titulo_vacante: str
    empresa: str
    cv_generado: str


class PostulacionOut(BaseModel):
    id: int
    usuario_id: int
    url_vacante: str
    titulo_vacante: str
    empresa: str
    cv_generado: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
