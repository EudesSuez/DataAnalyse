"""
Modelo de dados para Duplicado
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.database.connection import Base


class Duplicado(Base):
    """
    Modelo que representa um par de clientes duplicados
    """
    __tablename__ = "duplicados"

    id = Column(Integer, primary_key=True, index=True)
    cliente_a_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    cliente_b_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    
    # Informações dos clientes (para facilitar consultas)
    numero_cliente_a = Column(String, index=True)
    numero_cliente_b = Column(String, index=True)
    cliente_a_nome = Column(String)
    cliente_b_nome = Column(String)
    morada_a = Column(String)
    morada_b = Column(String)
    
    # Resultados da análise
    score_similaridade = Column(Float, nullable=False)
    classificacao = Column(String, nullable=False)  # "Duplicado Provável", "Suspeito", "Não Duplicado"
    motivo = Column(String)  # Ex: "NIF igual", "Nome + Rua semelhantes"
    
    # Relacionamentos
    cliente_a = relationship("Cliente", foreign_keys=[cliente_a_id], backref="duplicados_como_a")
    cliente_b = relationship("Cliente", foreign_keys=[cliente_b_id], backref="duplicados_como_b")

    def __repr__(self):
        return f"<Duplicado(cliente_a='{self.numero_cliente_a}', cliente_b='{self.numero_cliente_b}', score={self.score_similaridade:.2f})>"
