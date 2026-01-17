from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

import models
import schemas
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --------------------
# PÁGINAS HTML
# --------------------
@app.get("/")
def login_page():
    return FileResponse("static/login.html")

@app.get("/parques-ui")
def parques_page():
    return FileResponse("static/parques.html")

# --------------------
# LOGIN
# --------------------
@app.post("/login")
def login(data: schemas.Login, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario)\
                .filter(models.Usuario.username == data.username)\
                .first()

    if not usuario or usuario.password != data.password:
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    return {"message": "Login exitoso"}


@app.post("/registro", response_model=schemas.UsuarioResponse)
def registrar_usuario(
    usuario: schemas.UsuarioCreate,
    db: Session = Depends(get_db)
):
    existente = db.query(models.Usuario)\
                  .filter(models.Usuario.username == usuario.username)\
                  .first()

    if existente:
        raise HTTPException(status_code=400, detail="Usuario ya existe")

    nuevo = models.Usuario(
        username=usuario.username,
        password=usuario.password  # ⚠️ luego la ciframos
    )

    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return nuevo

# --------------------
# CRUD PARQUES
# --------------------
@app.post("/parques", response_model=schemas.ParqueResponse)
def crear_parque(parque: schemas.ParqueCreate, db: Session = Depends(get_db)):
    nuevo = models.Parque(**parque.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@app.get("/parques", response_model=list[schemas.ParqueResponse])
def obtener_parques(db: Session = Depends(get_db)):
    return db.query(models.Parque).all()

@app.delete("/parques/{parque_id}")
def eliminar_parque(parque_id: int, db: Session = Depends(get_db)):
    parque = db.query(models.Parque).filter(models.Parque.id == parque_id).first()
    if not parque:
        raise HTTPException(status_code=404, detail="Parque no encontrado")

    db.delete(parque)
    db.commit()
    return {"message": "Parque eliminado"}