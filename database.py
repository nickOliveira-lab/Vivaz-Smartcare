from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./vivaz.db" #DATABASE_URL diz onde fica o banco / "sqlite:///./vivaz.bd" cria um arquivo "monitoramento.db" na pasta do projeto
#engine é o "motor" que efetivamente conecta no banco "connect_args={"check_same_thread": False}"
engine = create_engine(     
    DATABASE_URL, connect_args={"check_same_thread": False}
)
#Sessionlocal cria "Sessões". Sempre que você precisar se comunicar com o banco de dados, vai criar uma sessão a partir daqui
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

base = declarative_base() #Base é a classe da qual os modelos (tabelas) vão herdar

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()