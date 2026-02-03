"""
Inicialização da base de dados
"""
from app.database.connection import engine, Base
from app.models.cliente import Cliente
from app.models.duplicado import Duplicado


def init_db():
    """
    Cria todas as tabelas na base de dados
    """
    Base.metadata.create_all(bind=engine)
    print("Base de dados inicializada com sucesso!")


if __name__ == "__main__":
    init_db()
