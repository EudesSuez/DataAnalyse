"""
Rotas para exportação de relatórios
"""
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.reports.export_excel import gerar_relatorio_excel
from datetime import datetime

router = APIRouter(prefix="/relatorio", tags=["Relatório"])


@router.get("/excel")
async def exportar_relatorio_excel(
    db: Session = Depends(get_db)
):
    """
    Exporta um relatório Excel com todos os duplicados encontrados
    
    O relatório contém:
    - Nº Cliente A / B
    - Nome Cliente A / B
    - Morada A / B
    - Score de similaridade
    - Classificação
    - Motivo da duplicação
    """
    try:
        excel_file = gerar_relatorio_excel(db)
        
        # Gerar nome do ficheiro com timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_duplicados_{timestamp}.xlsx"
        
        return StreamingResponse(
            excel_file,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar relatório: {str(e)}"
        )
