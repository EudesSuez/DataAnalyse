"""
Rotas para upload de ficheiro Excel
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.cliente import Cliente
from app.services.duplicados_service import normalizar_cliente
import pandas as pd
import io
from typing import List

router = APIRouter(prefix="/upload", tags=["Upload"])

# Colunas obrigatórias esperadas no Excel
COLUNAS_OBRIGATORIAS = [
    "Nº Cliente",
    "Nº Conta",
    "Nº Contrato",
    "Cliente",
    "Tipo Cliente",
    "CIL",
    "NIF",
    "Municipio",
    "Distrito",
    "Bairro",
    "Rua",
    "Morada/Apt/Caixa",
    "morada",
    "Tipo Medição",
    "Objecto Contrato",
    "Tarifario",
    "Estado Contrato"
]


def _normalizar_nome_coluna(nome: str) -> str:
    """Remove espaços e caracteres invisíveis do nome da coluna."""
    if not isinstance(nome, str):
        nome = str(nome)
    # Espaço normal, tab, non-breaking space (\xa0), etc.
    return nome.strip().replace("\xa0", " ").replace("\t", " ").strip()


def _normalizar_para_comparacao(nome: str) -> str:
    """Normalização mais agressiva para comparar cabeçalhos (º/°/. → o, typos comuns)."""
    s = _normalizar_nome_coluna(nome).lower()
    for old, new in [("º", "o"), ("°", "o"), (".o", "o"), ("n.o", "no"), ("contracto", "contrato")]:
        s = s.replace(old, new)
    return s


def _encontrar_linha_cabecalho(conteudo: bytes) -> int:
    """
    Tenta cada linha (0 a 15) como cabeçalho e escolhe a que tiver mais colunas esperadas.
    Assim funciona mesmo com linha de filtros "(Tudo)" ou "Unnamed" na primeira linha.
    """
    esperadas_norm = {_normalizar_para_comparacao(c) for c in COLUNAS_OBRIGATORIAS}
    melhor_linha = 0
    melhor_conta = 0
    bytes_io = io.BytesIO(conteudo)
    for header_row in range(min(15, 20)):
        try:
            df = pd.read_excel(bytes_io, engine='openpyxl', header=header_row)
            bytes_io.seek(0)
            if df.empty or len(df.columns) < 5:
                continue
            colunas_ficheiro = {_normalizar_para_comparacao(str(c)) for c in df.columns}
            # Contar quantas esperadas aparecem (match flexível: nome esperado contido no nome da coluna ou igual)
            conta = 0
            for esp in esperadas_norm:
                for col in colunas_ficheiro:
                    if esp == col or (esp in col) or (col in esp):
                        conta += 1
                        break
            if conta > melhor_conta:
                melhor_conta = conta
                melhor_linha = header_row
            if conta >= len(COLUNAS_OBRIGATORIAS):
                return header_row
        except Exception:
            bytes_io.seek(0)
            continue
    return melhor_linha if melhor_conta >= 3 else 0


def validar_ficheiro_excel(conteudo: bytes) -> pd.DataFrame:
    """
    Valida e lê o ficheiro Excel.
    Procura automaticamente a linha de cabeçalho (Nº Cliente, etc.), não assume que é a linha 0.
    """
    try:
        header_row = _encontrar_linha_cabecalho(conteudo)
        df = pd.read_excel(io.BytesIO(conteudo), engine='openpyxl', header=header_row)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Erro ao ler ficheiro Excel: {str(e)}"
        )
    
    if df.empty:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O ficheiro Excel está vazio ou sem dados."
        )
    
    # Normalizar nomes das colunas no DataFrame
    df.columns = [_normalizar_nome_coluna(str(c)) for c in df.columns]
    
    # Comparação flexível: construir mapeamento coluna_ficheiro -> coluna_canonica
    colunas_ficheiro_norm = {_normalizar_para_comparacao(str(c)): c for c in df.columns}
    rename_map = {}
    colunas_faltantes = []
    for esperada in COLUNAS_OBRIGATORIAS:
        e_norm = _normalizar_para_comparacao(esperada)
        encontrada = None
        for col_norm, col_original in colunas_ficheiro_norm.items():
            if e_norm == col_norm or e_norm in col_norm or col_norm in e_norm:
                encontrada = col_original
                break
        if encontrada is None:
            colunas_faltantes.append(esperada)
        elif encontrada != esperada:
            rename_map[encontrada] = esperada
    
    if colunas_faltantes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "mensagem": "Colunas obrigatórias em falta.",
                "colunas_em_falta": colunas_faltantes,
                "colunas_encontradas_no_ficheiro": list(df.columns),
            }
        )
    
    if rename_map:
        df = df.rename(columns=rename_map)
    
    # Ordenar colunas na ordem de COLUNAS_OBRIGATORIAS (usamos posição para ler, evita º/°)
    colunas_na_ordem = []
    for esperada in COLUNAS_OBRIGATORIAS:
        for col in df.columns:
            if _normalizar_para_comparacao(str(col)) == _normalizar_para_comparacao(esperada):
                colunas_na_ordem.append(col)
                break
    if len(colunas_na_ordem) == len(COLUNAS_OBRIGATORIAS):
        df = df[colunas_na_ordem].copy()
    
    return df


def _valor(row: pd.Series, i: int):
    """Valor da coluna i (0-based), ou None se vazio."""
    if i < 0 or i >= len(row):
        return None
    v = row.iloc[i]
    return str(v).strip() if pd.notna(v) and str(v).strip() else None


def processar_linha_para_cliente(row: pd.Series) -> Cliente:
    """
    Converte uma linha do DataFrame em Cliente.
    Usa posição das colunas (iloc) para evitar KeyError com º/°/encoding.
    Ordem: 0=Nº Cliente, 1=Nº Conta, 2=Nº Contrato, 3=Cliente, 4=Tipo Cliente, 5=CIL, 6=NIF,
    7=Municipio, 8=Distrito, 9=Bairro, 10=Rua, 11=Morada/Apt/Caixa, 12=morada, 13=Tipo Medição,
    14=Objecto Contrato, 15=Tarifario, 16=Estado Contrato.
    """
    return Cliente(
        numero_cliente=_valor(row, 0),
        numero_conta=_valor(row, 1),
        numero_contrato=_valor(row, 2),
        cliente=_valor(row, 3),
        tipo_cliente=_valor(row, 4),
        cil=_valor(row, 5),
        nif=_valor(row, 6),
        municipio=_valor(row, 7),
        distrito=_valor(row, 8),
        bairro=_valor(row, 9),
        rua=_valor(row, 10),
        morada_apt_caixa=_valor(row, 11),
        morada=_valor(row, 12),
        tipo_medicao=_valor(row, 13),
        objecto_contrato=_valor(row, 14),
        tarifario=_valor(row, 15),
        estado_contrato=_valor(row, 16),
    )


@router.post("/clientes", status_code=status.HTTP_201_CREATED)
async def upload_clientes(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Endpoint para upload de ficheiro Excel com dados de clientes
    
    Valida o ficheiro, lê os dados e guarda na base de dados
    """
    # Validar tipo de ficheiro
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ficheiro deve ser Excel (.xlsx ou .xls)"
        )
    
    # Ler conteúdo do ficheiro
    conteudo = await file.read()
    
    # Validar e ler Excel
    df = validar_ficheiro_excel(conteudo)
    
    # Processar cada linha
    clientes_adicionados = 0
    clientes_atualizados = 0
    erros = []
    
    for index, row in df.iterrows():
        try:
            # Verificar se cliente já existe (por Nº Cliente ou Nº Contrato) – acesso por posição
            numero_cliente = _valor(row, 0)
            numero_contrato = _valor(row, 2)
            
            cliente_existente = None
            if numero_cliente:
                cliente_existente = db.query(Cliente).filter(
                    Cliente.numero_cliente == numero_cliente
                ).first()
            
            if not cliente_existente and numero_contrato:
                cliente_existente = db.query(Cliente).filter(
                    Cliente.numero_contrato == numero_contrato
                ).first()
            
            if cliente_existente:
                # Atualizar cliente existente
                cliente_novo = processar_linha_para_cliente(row)
                for key, value in cliente_novo.__dict__.items():
                    if key != 'id' and value is not None:
                        setattr(cliente_existente, key, value)
                
                normalizar_cliente(cliente_existente)
                clientes_atualizados += 1
            else:
                # Criar novo cliente
                cliente = processar_linha_para_cliente(row)
                normalizar_cliente(cliente)
                db.add(cliente)
                clientes_adicionados += 1
                
        except Exception as e:
            erros.append(f"Linha {index + 2}: {str(e)}")  # +2 porque linha 1 é cabeçalho
    
    # Commit das alterações
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao guardar dados: {str(e)}"
        )
    
    return {
        "mensagem": "Ficheiro processado com sucesso",
        "total_linhas": len(df),
        "clientes_adicionados": clientes_adicionados,
        "clientes_atualizados": clientes_atualizados,
        "erros": erros if erros else None
    }
