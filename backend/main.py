from fastapi import FastAPI

from backend.api.routes.cv import router as cv_router
from backend.api.routes.usuario import router as usuario_router
from backend.api.routes.vacante import router as vacante_router
from backend.models import postulacion, usuario
from backend.models.database import Base, engine

app = FastAPI()


@app.on_event("startup")
def create_tables() -> None:
    Base.metadata.create_all(bind=engine)


app.include_router(vacante_router, prefix="/api")
app.include_router(cv_router, prefix="/api")
app.include_router(usuario_router, prefix="/api")


@app.get("/")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
