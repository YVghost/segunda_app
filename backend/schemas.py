from pydantic import BaseModel

class Login(BaseModel):
    username: str
    password: str


class ParqueBase(BaseModel):
    nombre_parque: str
    ubicacion: str
    nombre_registro: str


class ParqueCreate(ParqueBase):
    pass


class ParqueResponse(ParqueBase):
    id: int

    class Config:
        from_attributes = True

class UsuarioCreate(BaseModel):
    username: str
    password: str

class UsuarioResponse(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True

