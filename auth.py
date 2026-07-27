from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security_scheme = HTTPBearer()

SECRET_KEY = "troque-isso-por-uma-chave-secreta-bem-grande-e-aleatoria"
ALGORITHM = 'HS256'
EXPPIRACAO_MINUTOS = 60

def gerar_hash_senha(senha: str) -> str:
    return pwd_context.hash(senha)

def verificar_senha(senha_texto: str, senha_hash: str) -> bool: #compara a senha digitada com o hash salvo
    return pwd_context.verify(senha_texto, senha_hash)

def criar_token(dados: dict) -> str:#monta o token com os dados que você quiser (geralmente id e email do usuário) mais uma data de expiração (exp)
    dados_copia = dados.copy()
    expira_em = datetime.utcnow() + timedelta(minutes=EXPPIRACAO_MINUTOS)
    dados_copia.update({"exp": expira_em})
    return jwt.encode(dados_copia, SECRET_KEY, algorithm=ALGORITHM)

def verificar_token(credenciais: HTTPAuthorizationCredentials = Depends(security_scheme)) -> dict:
    token = credenciais.credentials
    credenciais_invalidas = HTTPException(
        status_code=401,
        detail="Credenciais inválidas",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        usuario_id: str = payload.get("sub")
        if usuario_id is None:
            raise credenciais_invalidas
        return payload
    except JWTError:
        raise credenciais_invalidas