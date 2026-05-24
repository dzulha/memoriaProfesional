from pydantic import BaseModel, HttpUrl


class CvGenerarRequest(BaseModel):
    url_vacante: HttpUrl
    usuario_id: int


class CvGenerarResponse(BaseModel):
    cv_markdown: str
    postulacion_id: int
