from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Optional, Any
from datetime import datetime

class UsuarioCreate(BaseModel): #O que a API espera receber no cadastro(inclui senha que o usuário digita)
    nome: str
    data_nascimento: date
    email: EmailStr #EmailStr: o Pydantic ja valida se é um formato de email válido
    senha: str

class UsuarioResponse(BaseModel): #O que a API vai devolver como resposta (Não tem senha por que nunca devolvemos a senha numa resposta)
    id: int
    nome: str
    data_nascimento: date
    email: str

    class Config: #Essa classe permite o Pydantic converter direto de um objeto do SQLAlchemy para esse schema
        from_attributes = True


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str

class TokenResponse(BaseModel):
    access_token: str
    toke_type: str = "bearer"

class EventoCreate(BaseModel):
    usuario_id : int
    tipo: str
    payload: dict

class EventoResponse(BaseModel):
    id: int
    usuario_id: int
    tipo: str
    payload: dict
    criado_em: datetime

    class Config:
        from_attributes = True

class AlertaResponse(BaseModel):
    id: int
    evento_id : int
    nivel: str
    status: str
    criado_em: datetime

    class Config:
        from_attributes = True

