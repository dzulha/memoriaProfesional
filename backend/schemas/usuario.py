from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class UsuarioCreate(BaseModel):
    email: EmailStr
    nombre: str


class UsuarioOut(BaseModel):
    id: int
    email: EmailStr
    nombre: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
