"""
Rotas para análise de duplicados
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.services.duplicados_service import analisar_duplicados
from typing import Dict

router = APIRouter(prefix="/analisar", tags=["Análise"])


@router.post("/duplicados", status_code=status.HTTP_200_OK)
async def executar_analise_duplicados(
    db: Session = Depends(get_db)
) -> Dict:
    """
    Executa a análise de duplicados para todos os clientes na base de dados
    
    Compara todos os pares de clientes e identifica possíveis duplicados
    baseado em similaridade de dados e regras de negócio.
    """
    try:
        resultado = analisar_duplicados(db)
        return {
            "mensagem": "Análise de duplicados concluída com sucesso",
            **resultado
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao executar análise: {str(e)}"
        )
