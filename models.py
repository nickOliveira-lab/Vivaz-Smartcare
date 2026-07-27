from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from database import base

class Usuario(base):
    __tablename__ = "usuarios" 
        #"__tablename__" nome da tabela
        #Column: cria a coluna da tabela
        #Integer/String/Date: determina o tipo do valor que essa coluna vai receber
        #primary_key: define que o valor da coluna serve para achar uma linha específica
        #index: cria um indice de busca para o banco de dados
        #nullable: Determina se o campo pode ou não ficar vazio
        #unique: Determina se o valor deve ser unico ou pode se repetir

    id = Column (Integer, primary_key=True, index=True) #id é a chave primaria
    nome = Column(String, nullable=False)
    data_nascimento = Column(Date)
    email = Column(String, unique=True, nullable=False)
    senha_hash = Column(String, nullable=False)

    eventos = relationship("Evento", back_populates="usuario")

class Evento(base):
    __tablename__ = "eventos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable = False)
    tipo = Column(String, nullable = False) # "gps" | "batimento" | "queda" | "sos"
    payload = Column(JSON, nullable=False)
    criado_em = Column(DateTime, default=datetime.utcnow)

    usuario = relationship("Usuario", back_populates="eventos")
    alerta = relationship("Alerta", back_populates="evento", uselist=False)

class Alerta(base):
    __tablename__ = "alertas"

    id = Column(Integer, primary_key=True, index=True)
    evento_id = Column(Integer, ForeignKey("eventos.id"), nullable=False)
    nivel = Column(String, nullable=False) # "info" | "atencao" | "critico"
    status = Column(String, default="pendente") # "pendente" | "visualizado" | "resolvido"
    criado_em = Column(DateTime, default=datetime.utcnow)

    evento = relationship("Evento", back_populates="alerta")

