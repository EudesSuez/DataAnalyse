"""
Rotas para consulta de resultados
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.services.duplicados_service import listar_duplicados
from app.models.duplicado import Duplicado
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter(prefix="/duplicados", tags=["Resultados"])


class DuplicadoResponse(BaseModel):
    """Schema de resposta para duplicado"""
    id: int
    numero_cliente_a: str
    numero_cliente_b: str
    cliente_a_nome: Optional[str]
    cliente_b_nome: Optional[str]
    morada_a: Optional[str]
    morada_b: Optional[str]
    score_similaridade: float
    classificacao: str
    motivo: Optional[str]
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[DuplicadoResponse])
async def listar_duplicados_endpoint(
    classificacao: Optional[str] = Query(None, description="Filtrar por classificação"),
    db: Session = Depends(get_db)
):
    """
    Lista todos os duplicados encontrados
    
    Pode filtrar por classificação:
    - "Duplicado Provável"
    - "Suspeito"
    - "Não Duplicado"
    """
    duplicados = listar_duplicados(db, classificacao)
    return duplicados


@router.get("/estatisticas")
async def obter_estatisticas(
    db: Session = Depends(get_db)
):
    """
    Retorna estatísticas sobre os duplicados encontrados
    """
    total = db.query(Duplicado).count()
    duplicados_provaveis = db.query(Duplicado).filter(
        Duplicado.classificacao == "Duplicado Provável"
    ).count()
    suspeitos = db.query(Duplicado).filter(
        Duplicado.classificacao == "Suspeito"
    ).count()
    
    return {
        "total_duplicados": total,
        "duplicados_provaveis": duplicados_provaveis,
        "suspeitos": suspeitos
    }
