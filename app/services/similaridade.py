"""
Serviço de cálculo de similaridade entre clientes
"""
from rapidfuzz import fuzz
from typing import Dict, Optional
from app.services.normalizacao import normalizar_nome_cliente, normalizar_morada, normalizar_campo


# Pesos para cálculo de similaridade ponderada
PESOS = {
    "cliente": 0.40,      # 40%
    "municipio": 0.15,    # 15%
    "bairro": 0.15,       # 15%
    "rua": 0.15,          # 15%
    "morada": 0.15,       # 15%
}


def calcular_similaridade_string(str1: Optional[str], str2: Optional[str]) -> float:
    """
    Calcula a similaridade entre duas strings usando ratio do rapidfuzz
    Retorna um valor entre 0 e 100
    """
    if not str1 and not str2:
        return 100.0  # Ambos vazios = 100% similar
    
    if not str1 or not str2:
        return 0.0  # Um vazio e outro não = 0% similar
    
    # Usar ratio do rapidfuzz (0-100)
    return fuzz.ratio(str(str1), str(str2))


def calcular_similaridade_ponderada(
    cliente_a: Dict,
    cliente_b: Dict
) -> Dict:
    """
    Calcula a similaridade ponderada entre dois clientes
    
    Args:
        cliente_a: Dicionário com dados normalizados do cliente A
        cliente_b: Dicionário com dados normalizados do cliente B
    
    Returns:
        Dicionário com score total e scores individuais
    """
    # Normalizar campos se necessário
    cliente_a_norm = normalizar_nome_cliente(cliente_a.get("cliente", ""))
    cliente_b_norm = normalizar_nome_cliente(cliente_b.get("cliente", ""))
    
    municipio_a_norm = normalizar_campo(cliente_a.get("municipio", ""))
    municipio_b_norm = normalizar_campo(cliente_b.get("municipio", ""))
    
    bairro_a_norm = normalizar_campo(cliente_a.get("bairro", ""))
    bairro_b_norm = normalizar_campo(cliente_b.get("bairro", ""))
    
    rua_a_norm = normalizar_campo(cliente_a.get("rua", ""))
    rua_b_norm = normalizar_campo(cliente_b.get("rua", ""))
    
    # Morada completa (pode usar morada ou morada_apt_caixa)
    morada_a = cliente_a.get("morada", "") or cliente_a.get("morada_apt_caixa", "")
    morada_b = cliente_b.get("morada", "") or cliente_b.get("morada_apt_caixa", "")
    morada_a_norm = normalizar_morada(morada_a)
    morada_b_norm = normalizar_morada(morada_b)
    
    # Calcular similaridades individuais
    sim_cliente = calcular_similaridade_string(cliente_a_norm, cliente_b_norm)
    sim_municipio = calcular_similaridade_string(municipio_a_norm, municipio_b_norm)
    sim_bairro = calcular_similaridade_string(bairro_a_norm, bairro_b_norm)
    sim_rua = calcular_similaridade_string(rua_a_norm, rua_b_norm)
    sim_morada = calcular_similaridade_string(morada_a_norm, morada_b_norm)
    
    # Calcular score ponderado
    score_total = (
        sim_cliente * PESOS["cliente"] +
        sim_municipio * PESOS["municipio"] +
        sim_bairro * PESOS["bairro"] +
        sim_rua * PESOS["rua"] +
        sim_morada * PESOS["morada"]
    )
    
    return {
        "score_total": round(score_total, 2),
        "scores_individuais": {
            "cliente": round(sim_cliente, 2),
            "municipio": round(sim_municipio, 2),
            "bairro": round(sim_bairro, 2),
            "rua": round(sim_rua, 2),
            "morada": round(sim_morada, 2),
        }
    }


def verificar_nif_igual(nif_a: Optional[str], nif_b: Optional[str]) -> bool:
    """
    Verifica se dois NIFs são iguais (ignorando espaços e caracteres especiais)
    """
    if not nif_a or not nif_b:
        return False
    
    # Limpar NIFs (remover espaços e caracteres especiais)
    nif_a_limpo = ''.join(filter(str.isdigit, str(nif_a)))
    nif_b_limpo = ''.join(filter(str.isdigit, str(nif_b)))
    
    # Se ambos forem vazios após limpeza, não são iguais
    if not nif_a_limpo or not nif_b_limpo:
        return False
    
    return nif_a_limpo == nif_b_limpo


def classificar_duplicado(score: float, nif_igual: bool = False) -> tuple:
    """
    Classifica um resultado de duplicado baseado no score
    
    Returns:
        (classificacao, motivo) - tupla com classificação e motivo
    """
    if nif_igual:
        return ("Duplicado Provável", "NIF igual")
    
    if score >= 85:
        return ("Duplicado Provável", f"Score de similaridade: {score:.2f}%")
    elif score >= 70:
        return ("Suspeito", f"Score de similaridade: {score:.2f}%")
    else:
        return ("Não Duplicado", f"Score de similaridade: {score:.2f}%")
