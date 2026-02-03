# Exemplo de Uso da API

Este documento mostra como usar a API passo a passo.

## 1. Iniciar o Servidor

```bash
python run.py
```

Ou:

```bash
uvicorn app.main:app --reload
```

A API estará disponível em: `http://localhost:8000`

## 2. Acessar a Documentação

Abra no navegador:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 3. Upload de Ficheiro Excel

### Via Swagger UI:
1. Acesse `http://localhost:8000/docs`
2. Encontre o endpoint `POST /upload/clientes`
3. Clique em "Try it out"
4. Clique em "Choose File" e selecione o seu ficheiro Excel
5. Clique em "Execute"

### Via cURL:
```bash
curl -X POST "http://localhost:8000/upload/clientes" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@seu_ficheiro.xlsx"
```

### Via Python:
```python
import requests

url = "http://localhost:8000/upload/clientes"
files = {"file": open("seu_ficheiro.xlsx", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

## 4. Executar Análise de Duplicados

### Via Swagger UI:
1. Encontre o endpoint `POST /analisar/duplicados`
2. Clique em "Try it out"
3. Clique em "Execute"

### Via cURL:
```bash
curl -X POST "http://localhost:8000/analisar/duplicados" \
  -H "accept: application/json"
```

### Via Python:
```python
import requests

url = "http://localhost:8000/analisar/duplicados"
response = requests.post(url)
print(response.json())
```

## 5. Consultar Duplicados Encontrados

### Via Swagger UI:
1. Encontre o endpoint `GET /duplicados`
2. Clique em "Try it out"
3. (Opcional) Adicione o parâmetro `classificacao` para filtrar
4. Clique em "Execute"

### Via cURL:
```bash
# Todos os duplicados
curl -X GET "http://localhost:8000/duplicados" \
  -H "accept: application/json"

# Apenas duplicados prováveis
curl -X GET "http://localhost:8000/duplicados?classificacao=Duplicado%20Provável" \
  -H "accept: application/json"
```

## 6. Obter Estatísticas

### Via Swagger UI:
1. Encontre o endpoint `GET /duplicados/estatisticas`
2. Clique em "Try it out"
3. Clique em "Execute"

### Via cURL:
```bash
curl -X GET "http://localhost:8000/duplicados/estatisticas" \
  -H "accept: application/json"
```

## 7. Exportar Relatório Excel

### Via Swagger UI:
1. Encontre o endpoint `GET /relatorio/excel`
2. Clique em "Try it out"
3. Clique em "Execute"
4. O ficheiro será baixado automaticamente

### Via cURL:
```bash
curl -X GET "http://localhost:8000/relatorio/excel" \
  -H "accept: application/json" \
  --output relatorio_duplicados.xlsx
```

### Via Python:
```python
import requests

url = "http://localhost:8000/relatorio/excel"
response = requests.get(url)
with open("relatorio_duplicados.xlsx", "wb") as f:
    f.write(response.content)
print("Relatório salvo!")
```

## Fluxo Completo

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Upload
print("1. Fazendo upload do ficheiro...")
with open("clientes.xlsx", "rb") as f:
    response = requests.post(f"{BASE_URL}/upload/clientes", files={"file": f})
    print(response.json())

# 2. Analisar
print("\n2. Executando análise...")
response = requests.post(f"{BASE_URL}/analisar/duplicados")
print(response.json())

# 3. Ver estatísticas
print("\n3. Estatísticas:")
response = requests.get(f"{BASE_URL}/duplicados/estatisticas")
print(response.json())

# 4. Listar duplicados
print("\n4. Duplicados encontrados:")
response = requests.get(f"{BASE_URL}/duplicados")
duplicados = response.json()
print(f"Total: {len(duplicados)}")
for dup in duplicados[:5]:  # Mostrar apenas os 5 primeiros
    print(f"  - {dup['numero_cliente_a']} vs {dup['numero_cliente_b']}: {dup['score_similaridade']}%")

# 5. Exportar relatório
print("\n5. Exportando relatório...")
response = requests.get(f"{BASE_URL}/relatorio/excel")
with open("relatorio_final.xlsx", "wb") as f:
    f.write(response.content)
print("Relatório exportado com sucesso!")
```
