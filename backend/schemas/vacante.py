from pydantic import BaseModel, HttpUrl


class VacanteAnalizarRequest(BaseModel):
    url: HttpUrl


class VacanteAnalizarResponse(BaseModel):
    texto_limpio: str
    url: str
    exito: bool
