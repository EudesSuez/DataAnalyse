# Análise de Duplicados - Empresa de Água

Aplicação backend em Python (FastAPI) para análise de uma base de dados de uma empresa de água, com o objectivo de identificar clientes duplicados a partir de um ficheiro Excel carregado pelo utilizador.

## 🚀 Funcionalidades

- **Upload de Ficheiro Excel**: Validação e importação de dados de clientes
- **Normalização de Dados**: Remoção de acentos, normalização de abreviações e limpeza de dados
- **Análise de Duplicados**: Identificação de clientes duplicados usando fuzzy matching
- **Classificação Inteligente**: Classificação automática em "Duplicado Provável", "Suspeito" ou "Não Duplicado"
- **Exportação de Relatórios**: Geração de relatórios Excel com resultados da análise

## 📋 Requisitos

- **Python 3.11 ou 3.12** (recomendado). Python 3.14 ainda não é suportado por pandas/numpy.
- pip (ou use `python -m pip`)

## 🔧 Instalação

1. Clone o repositório ou navegue até à pasta do projeto:
```bash
cd AnaliseData
```

2. Crie um ambiente virtual (recomendado):
```bash
python -m venv venv
```

3. Ative o ambiente virtual:
- Windows:
```bash
venv\Scripts\activate
```
- Linux/Mac:
```bash
source venv/bin/activate
```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

## 🏃 Executar a Aplicação

1. Inicie o servidor:
```bash
uvicorn app.main:app --reload
```

2. Acesse a documentação interativa (Swagger):
```
http://localhost:8000/docs
```

Ou a documentação alternativa (ReDoc):
```
http://localhost:8000/redoc
```

## 📥 Formato do Ficheiro Excel

O ficheiro Excel deve conter exactamente as seguintes colunas:

- Nº Cliente
- Nº Conta
- Nº Contrato
- Cliente
- Tipo Cliente
- CIL
- NIF
- Municipio
- Distrito
- Bairro
- Rua
- Morada/Apt/Caixa
- morada
- Tipo Medição
- Objecto Contrato
- Tarifario
- Estado Contrato

## 🔌 Endpoints da API

### 1. Upload de Clientes
```
POST /upload/clientes
```
Faz upload de um ficheiro Excel com dados de clientes.

**Parâmetros:**
- `file`: Ficheiro Excel (.xlsx)

**Resposta:**
```json
{
  "mensagem": "Ficheiro processado com sucesso",
  "total_linhas": 100,
  "clientes_adicionados": 95,
  "clientes_atualizados": 5,
  "erros": null
}
```

### 2. Analisar Duplicados
```
POST /analisar/duplicados
```
Executa a análise de duplicados para todos os clientes na base de dados.

**Resposta:**
```json
{
  "mensagem": "Análise de duplicados concluída com sucesso",
  "total_clientes": 100,
  "total_comparacoes": 4950,
  "duplicados_encontrados": 15
}
```

### 3. Listar Duplicados
```
GET /duplicados
```
Lista todos os duplicados encontrados.

**Parâmetros opcionais:**
- `classificacao`: Filtrar por classificação ("Duplicado Provável", "Suspeito", "Não Duplicado")

### 4. Estatísticas
```
GET /duplicados/estatisticas
```
Retorna estatísticas sobre os duplicados encontrados.

### 5. Exportar Relatório Excel
```
GET /relatorio/excel
```
Gera e faz download de um relatório Excel com todos os duplicados.

## 🧠 Regras de Similaridade

A aplicação usa os seguintes pesos para calcular a similaridade:

- **Cliente (Nome)**: 40%
- **Município**: 15%
- **Bairro**: 15%
- **Rua**: 15%
- **Morada (detalhe)**: 15%

## 📊 Classificação de Duplicados

- **≥ 85%** ou **NIF igual** → Duplicado Provável
- **70-84%** → Suspeito
- **< 70%** → Não Duplicado

## 📁 Estrutura do Projeto

```
app/
├── main.py                 # Aplicação principal FastAPI
├── api/
│   ├── routes_upload.py    # Rotas de upload
│   ├── routes_analise.py   # Rotas de análise
│   ├── routes_resultados.py # Rotas de resultados
│   └── routes_relatorio.py # Rotas de relatórios
├── services/
│   ├── normalizacao.py     # Serviço de normalização
│   ├── similaridade.py     # Serviço de similaridade
│   └── duplicados_service.py # Serviço principal de duplicados
├── models/
│   ├── cliente.py          # Modelo Cliente
│   └── duplicado.py        # Modelo Duplicado
├── database/
│   ├── connection.py       # Conexão com BD
│   └── init_db.py          # Inicialização da BD
└── reports/
    └── export_excel.py     # Exportação de relatórios
```

## 🗄️ Base de Dados

A aplicação usa SQLite por padrão (para desenvolvimento). A base de dados é criada automaticamente na primeira execução.

Para usar PostgreSQL em produção, defina a variável de ambiente:
```bash
DATABASE_URL=postgresql://user:password@localhost/dbname
```

## 🧪 Testar a Aplicação

1. Inicie o servidor
2. Acesse `http://localhost:8000/docs`
3. Use o endpoint `/upload/clientes` para fazer upload de um ficheiro Excel
4. Execute a análise com `/analisar/duplicados`
5. Consulte os resultados em `/duplicados`
6. Exporte o relatório com `/relatorio/excel`

## 🔮 Evoluções Futuras

- Integração com Machine Learning para melhorar detecção
- Integração com Power BI
- Integração com sistemas comerciais
- Dashboard web para visualização
- API de autenticação e autorização

## 📝 Licença

Este projeto foi desenvolvido para análise de dados de clientes duplicados.

## 👤 Autor

Desenvolvido para análise de dados de empresa de água.
