"""
Serviço de normalização de dados
"""
import unicodedata
import re
from typing import Optional


def remover_acentos(texto: Optional[str]) -> str:
    """
    Remove acentos e caracteres especiais de um texto
    """
    if not texto:
        return ""
    
    # Normalizar para NFD (decomposição) e remover diacríticos
    texto = unicodedata.normalize('NFD', str(texto))
    texto = texto.encode('ascii', 'ignore').decode('ascii')
    
    return texto


def normalizar_abreviacoes(texto: Optional[str]) -> str:
    """
    Normaliza abreviações comuns
    """
    if not texto:
        return ""
    
    texto = str(texto).upper().strip()
    
    # Dicionário de abreviações comuns
    abreviacoes = {
        r'\bRUA\b': 'RUA',
        r'\bAV\b': 'AVENIDA',
        r'\bAV\.\b': 'AVENIDA',
        r'\bAVENIDA\b': 'AVENIDA',
        r'\bPR\b': 'PRACA',
        r'\bPR\.\b': 'PRACA',
        r'\bPRACA\b': 'PRACA',
        r'\bLGO\b': 'LARGO',
        r'\bLARGO\b': 'LARGO',
        r'\bAPT\b': 'APARTAMENTO',
        r'\bAP\b': 'APARTAMENTO',
        r'\bAP\.\b': 'APARTAMENTO',
        r'\bAPARTAMENTO\b': 'APARTAMENTO',
        r'\bBL\b': 'BLOCO',
        r'\bBLOCO\b': 'BLOCO',
        r'\bNR\b': 'NUMERO',
        r'\bN\b': 'NUMERO',
        r'\bNº\b': 'NUMERO',
        r'\bNUMERO\b': 'NUMERO',
    }
    
    for abrev, completo in abreviacoes.items():
        texto = re.sub(abrev, completo, texto, flags=re.IGNORECASE)
    
    return texto


def limpar_texto(texto: Optional[str]) -> str:
    """
    Limpa e normaliza um texto completamente
    """
    if not texto:
        return ""
    
    # Converter para string e remover espaços extras
    texto = str(texto).strip()
    
    # Remover acentos
    texto = remover_acentos(texto)
    
    # Converter para maiúsculas
    texto = texto.upper()
    
    # Normalizar espaços múltiplos
    texto = re.sub(r'\s+', ' ', texto)
    
    # Normalizar abreviações
    texto = normalizar_abreviacoes(texto)
    
    # Remover caracteres especiais, mantendo apenas letras, números e espaços
    texto = re.sub(r'[^A-Z0-9\s]', '', texto)
    
    return texto.strip()


def normalizar_nome_cliente(nome: Optional[str]) -> str:
    """
    Normaliza o nome do cliente
    """
    return limpar_texto(nome)


def normalizar_morada(morada: Optional[str]) -> str:
    """
    Normaliza uma morada
    """
    return limpar_texto(morada)


def normalizar_campo(campo: Optional[str]) -> str:
    """
    Normaliza um campo genérico
    """
    return limpar_texto(campo)
