"""
Modelo de dados para Cliente
"""
from sqlalchemy import Column, Integer, String
from app.database.connection import Base


class Cliente(Base):
    """
    Modelo que representa um cliente da empresa de água
    """
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    numero_cliente = Column(String, unique=True, index=True, nullable=False)
    numero_conta = Column(String, index=True)
    numero_contrato = Column(String, unique=True, index=True)
    cliente = Column(String, index=True)  # Nome do cliente
    tipo_cliente = Column(String)
    cil = Column(String)
    nif = Column(String, index=True)
    municipio = Column(String, index=True)
    distrito = Column(String)
    bairro = Column(String, index=True)
    rua = Column(String, index=True)
    morada_apt_caixa = Column(String)
    morada = Column(String, index=True)
    tipo_medicao = Column(String)
    objecto_contrato = Column(String)
    tarifario = Column(String)
    estado_contrato = Column(String)

    # Campos normalizados para comparação
    cliente_normalizado = Column(String)
    municipio_normalizado = Column(String)
    bairro_normalizado = Column(String)
    rua_normalizado = Column(String)
    morada_normalizada = Column(String)

    def __repr__(self):
        return f"<Cliente(numero_cliente='{self.numero_cliente}', cliente='{self.cliente}')>"
