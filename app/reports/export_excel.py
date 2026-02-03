"""
Módulo para exportação de relatórios em Excel
"""
from sqlalchemy.orm import Session
from app.models.duplicado import Duplicado
import pandas as pd
from io import BytesIO
from typing import Optional


def gerar_relatorio_excel(db: Session) -> BytesIO:
    """
    Gera um relatório Excel com todos os duplicados encontrados
    
    Returns:
        BytesIO com o conteúdo do ficheiro Excel
    """
    # Buscar todos os duplicados ordenados por score
    duplicados = db.query(Duplicado).order_by(
        Duplicado.score_similaridade.desc()
    ).all()
    
    # Preparar dados para o DataFrame
    dados = []
    for dup in duplicados:
        dados.append({
            "Nº Cliente A": dup.numero_cliente_a,
            "Cliente A": dup.cliente_a_nome,
            "Morada A": dup.morada_a,
            "Nº Cliente B": dup.numero_cliente_b,
            "Cliente B": dup.cliente_b_nome,
            "Morada B": dup.morada_b,
            "Score Similaridade (%)": round(dup.score_similaridade, 2),
            "Classificação": dup.classificacao,
            "Motivo": dup.motivo
        })
    
    # Criar DataFrame
    df = pd.DataFrame(dados)
    
    # Criar Excel em memória
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Duplicados', index=False)
        
        # Ajustar largura das colunas
        worksheet = writer.sheets['Duplicados']
        for idx, col in enumerate(df.columns):
            max_length = max(
                df[col].astype(str).map(len).max(),
                len(col)
            ) + 2
            worksheet.column_dimensions[chr(65 + idx)].width = min(max_length, 50)
    
    output.seek(0)
    return output
