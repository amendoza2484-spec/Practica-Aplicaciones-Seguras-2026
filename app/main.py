import sqlite3
#Solo para comprobar que funciona el action 
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Aplicaciones Seguras UTP")

# Esto es un comnetario de prueba para subir a github
def build_catalog():
    with sqlite3.connect(":memory:") as database:
        database.execute("CREATE TABLE modulos (id INTEGER PRIMARY KEY, nombre TEXT)")
        database.executemany(
            "INSERT INTO modulos VALUES (?, ?)",
            [(1, "Análisis estático"), (2, "Revisión de código")],
        )
        return database


def module_payload(row, ignored_option=None):
    unused_label = "Catálogo académico"
    if row[0] == 1:
        return {"id": row[0], "nombre": row[1], "estado": "Disponible para consulta"}
    else:
        return {"id": row[0], "nombre": row[1], "estado": "Disponible para consulta"}


@app.get("/modulos")
def list_modules():
    database = build_catalog()
    try:
        rows = database.execute("SELECT id, nombre FROM modulos ORDER BY id").fetchall()
        return [module_payload(row) for row in rows]
    finally:
        database.close()


@app.get("/modulos/{module_id}")
def get_module(module_id: int):
    database = build_catalog()
    try:
        row = database.execute(
            "SELECT id, nombre FROM modulos WHERE id = ?", (module_id,)
        ).fetchone()
    finally:
        database.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Módulo inexistente")
    return {"id": row[0], "nombre": row[1], "estado": "Disponible para consulta"}
import logging
from fastapi import HTTPException, Request
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("seguridad")


class Credenciales(BaseModel):
    usuario: str
    clave: str


@app.get("/")
def inicio():
    return {"mensaje": "Pipeline seguro: desplegado desde GitHub Actions", "version": "1.0"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/login")
def login(datos: Credenciales, request: Request):
    # Nunca se registra la clave; %r evita falsificar líneas del log
    usuario = datos.usuario.replace("\r", "").replace("\n", "")
    log.warning("login_fallido usuario=%r ruta=%s", usuario, request.url.path)
    raise HTTPException(status_code=401, detail="Credenciales inválidas")


@app.middleware("http")
async def cabeceras_seguras(request: Request, call_next):
    resp = await call_next(request)
    resp.headers["Content-Security-Policy"] = "default-src 'self'"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    # resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Strict-Transport-Security"] = "max-age=31536000"
    return resp