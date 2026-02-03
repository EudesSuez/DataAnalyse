"""
Serviço principal para análise de duplicados
"""
from sqlalchemy.orm import Session
from typing import List, Dict
from app.models.cliente import Cliente
from app.models.duplicado import Duplicado
from app.services.normalizacao import (
    normalizar_nome_cliente,
    normalizar_morada,
    normalizar_campo
)
from app.services.similaridade import (
    calcular_similaridade_ponderada,
    verificar_nif_igual,
    classificar_duplicado
)


def normalizar_cliente(cliente: Cliente) -> Cliente:
    """
    Normaliza os campos de um cliente e atualiza os campos normalizados
    """
    cliente.cliente_normalizado = normalizar_nome_cliente(cliente.cliente)
    cliente.municipio_normalizado = normalizar_campo(cliente.municipio)
    cliente.bairro_normalizado = normalizar_campo(cliente.bairro)
    cliente.rua_normalizado = normalizar_campo(cliente.rua)
    cliente.morada_normalizada = normalizar_morada(
        cliente.morada or cliente.morada_apt_caixa
    )
    return cliente


def cliente_para_dict(cliente: Cliente) -> Dict:
    """
    Converte um objeto Cliente para dicionário
    """
    return {
        "id": cliente.id,
        "numero_cliente": cliente.numero_cliente,
        "numero_conta": cliente.numero_conta,
        "numero_contrato": cliente.numero_contrato,
        "cliente": cliente.cliente,
        "tipo_cliente": cliente.tipo_cliente,
        "cil": cliente.cil,
        "nif": cliente.nif,
        "municipio": cliente.municipio,
        "distrito": cliente.distrito,
        "bairro": cliente.bairro,
        "rua": cliente.rua,
        "morada_apt_caixa": cliente.morada_apt_caixa,
        "morada": cliente.morada,
        "tipo_medicao": cliente.tipo_medicao,
        "objecto_contrato": cliente.objecto_contrato,
        "tarifario": cliente.tarifario,
        "estado_contrato": cliente.estado_contrato,
    }


def analisar_duplicados(db: Session) -> Dict:
    """
    Executa a análise de duplicados para todos os clientes na base de dados
    
    Returns:
        Dicionário com estatísticas da análise
    """
    # Buscar todos os clientes
    clientes = db.query(Cliente).all()
    
    # Normalizar todos os clientes
    for cliente in clientes:
        normalizar_cliente(cliente)
    
    db.commit()
    
    # Limpar duplicados anteriores
    db.query(Duplicado).delete()
    db.commit()
    
    total_comparacoes = 0
    duplicados_encontrados = 0
    
    # Comparar cada par de clientes
    for i in range(len(clientes)):
        cliente_a = clientes[i]
        
        for j in range(i + 1, len(clientes)):
            cliente_b = clientes[j]
            total_comparacoes += 1
            
            # Verificar NIF primeiro (regra de negócio)
            nif_igual = verificar_nif_igual(cliente_a.nif, cliente_b.nif)
            
            # Calcular similaridade
            cliente_a_dict = cliente_para_dict(cliente_a)
            cliente_b_dict = cliente_para_dict(cliente_b)
            
            resultado = calcular_similaridade_ponderada(cliente_a_dict, cliente_b_dict)
            score = resultado["score_total"]
            
            # Se NIF igual, considerar duplicado independente do score
            if nif_igual:
                score = 100.0  # Forçar score máximo quando NIF é igual
            
            # Classificar
            classificacao, motivo = classificar_duplicado(score, nif_igual)
            
            # Guardar apenas se for "Duplicado Provável" ou "Suspeito"
            if classificacao in ["Duplicado Provável", "Suspeito"]:
                duplicados_encontrados += 1
                
                # Criar morada completa para exibição
                morada_a = cliente_a.morada or cliente_a.morada_apt_caixa or ""
                morada_b = cliente_b.morada or cliente_b.morada_apt_caixa or ""
                
                duplicado = Duplicado(
                    cliente_a_id=cliente_a.id,
                    cliente_b_id=cliente_b.id,
                    numero_cliente_a=cliente_a.numero_cliente,
                    numero_cliente_b=cliente_b.numero_cliente,
                    cliente_a_nome=cliente_a.cliente,
                    cliente_b_nome=cliente_b.cliente,
                    morada_a=morada_a,
                    morada_b=morada_b,
                    score_similaridade=score,
                    classificacao=classificacao,
                    motivo=motivo
                )
                
                db.add(duplicado)
    
    db.commit()
    
    return {
        "total_clientes": len(clientes),
        "total_comparacoes": total_comparacoes,
        "duplicados_encontrados": duplicados_encontrados
    }


def listar_duplicados(db: Session, classificacao: str = None) -> List[Duplicado]:
    """
    Lista todos os duplicados encontrados
    
    Args:
        db: Sessão da base de dados
        classificacao: Filtrar por classificação (opcional)
    
    Returns:
        Lista de duplicados
    """
    query = db.query(Duplicado)
    
    if classificacao:
        query = query.filter(Duplicado.classificacao == classificacao)
    
    return query.order_by(Duplicado.score_similaridade.desc()).all()
