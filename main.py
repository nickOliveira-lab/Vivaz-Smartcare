from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, base, get_db
import models
import schemas
from auth import gerar_hash_senha, verificar_senha, criar_token, verificar_token
from regras import avaliar_evento
from typing import List

base.metadata.create_all(bind=engine) #Essa kinha olha todos os modelos que heraram da classe Base e cria tabelas corespondentes no banco se elas não existirem

app =  FastAPI()

@app.get("/")
def raiz():
    return {"mensagem": "A API do sistema de monitoramento está no ar!"}

@app.post("/usuarios", response_model=schemas.UsuarioResponse) #Garante que a resposta segue aquele formato(sem senha)
def cadastrar_usuario(usuario: schemas.UsuarioCreate, db: Session = Depends(get_db)):#Depends(get_db) injeta uma sessão de banco na rota autimaticamente.
    usuario_existente = db.query(models.Usuario).filter(
        models.Usuario.email == usuario.email
    ).first() #db.query(...).filter(...).first() → busca se já existe um usuário com aquele email

    if usuario_existente:
        raise HTTPException(status_code=400, detail="Email já cadastrado") #Foma padrão do FastAPI de retornar erros HTTP (aqui, erro 400 se o email já existe)

    novo_usuario = models.Usuario(
        nome=usuario.nome,
        data_nascimento=usuario.data_nascimento,
        email=usuario.email,
        senha_hash=gerar_hash_senha(usuario.senha)
    )

    db.add(novo_usuario) #Prepara o novo registro
    db.commit() #Efetivamente salva no banco
    db.refresh(novo_usuario) #Atualiza o objeto Python com os dados gerados pelo banco(como id que só existe depois de salvar)

    return novo_usuario

@app.post('/login', response_model=schemas.TokenResponse)
def login(dados: schemas.LoginRequest, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(
        models.Usuario.email == dados.email
    ).first()

    if not usuario or not verificar_senha(dados.senha, usuario.senha_hash):
        raise HTTPException(status_code=401, detail="Email ou senha inválidos")
    token = criar_token({"sub": str(usuario.id), "email": usuario.email})

    return {"access_token": token}

@app.get("/usuarios/{usuario_id}", response_model=schemas.UsuarioResponse)
def buscar_usuario(usuario_id: int, db: Session = Depends(get_db), payload: dict = Depends(verificar_token)):
    usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return usuario

@app.post("/eventos", response_model=schemas.EventoResponse)
def receber_evento(evento: schemas.EventoCreate, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.id == evento.usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    novo_evento = models.Evento(
        usuario_id=evento.usuario_id,
        tipo=evento.tipo,
        payload=evento.payload
    )
    db.add(novo_evento)
    db.commit()
    db.refresh(novo_evento)

    resultado = avaliar_evento(evento.tipo, evento.payload)
    if resultado:
        novo_alerta = models.Alerta(
            evento_id=novo_evento.id,
            nivel=resultado["nivel"]
        )
        db.add(novo_alerta)
        db.commit()

    return novo_evento

@app.get("/eventos/{usuario_id}", response_model=List[schemas.EventoResponse])
def listar_eventos(usuario_id: int, db: Session = Depends(get_db), payload: dict = Depends(verificar_token)):
    return db.query(models.Evento).filter(models.Evento.usuario_id == usuario_id).order_by(models.Evento.criado_em.desc()).all()


@app.get("/alertas/{usuario_id}", response_model=List[schemas.AlertaResponse])
def listar_alertas(usuario_id: int, db: Session = Depends(get_db), payload: dict = Depends(verificar_token)):
    return (
        db.query(models.Alerta)
        .join(models.Evento)
        .filter(models.Evento.usuario_id == usuario_id)
        .order_by(models.Alerta.criado_em.desc())
        .all()
    )