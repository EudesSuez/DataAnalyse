"""
Aplicação principal FastAPI para análise de duplicados
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import engine, Base
from app.database.init_db import init_db
from app.api.routes_upload import router as upload_router
from app.api.routes_analise import router as analise_router
from app.api.routes_resultados import router as resultados_router
from app.api.routes_relatorio import router as relatorio_router

# Criar aplicação FastAPI
app = FastAPI(
    title="Análise de Duplicados - Empresa de Água",
    description="API para análise e identificação de clientes duplicados",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar origens permitidas
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rotas
app.include_router(upload_router)
app.include_router(analise_router)
app.include_router(resultados_router)
app.include_router(relatorio_router)


@app.on_event("startup")
async def startup_event():
    """
    Inicializa a base de dados ao iniciar a aplicação
    """
    init_db()


@app.get("/")
async def root():
    """
    Endpoint raiz
    """
    return {
        "mensagem": "API de Análise de Duplicados",
        "versao": "1.0.0",
        "documentacao": "/docs"
    }


@app.get("/health")
async def health_check():
    """
    Endpoint de verificação de saúde da aplicação
    """
    return {"status": "ok"}
