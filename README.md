# Digital Twin Chatbot

![Platform](https://img.shields.io/badge/platform-Windows-blue)
![Language](https://img.shields.io/badge/language-Python-lightgrey)

Chatbot em Python que simula um “digital twin” de uma pessoa com base nos dados do perfil dessa pessoa.


# Estrutura do Projeto
```text
.
├── api.py # Ponto de entrada da aplicação FastAPI
│
├── src/
│ ├── profiles/ # Perfis JSON dos digitais twins
│ │ ├── joao.json
│ │ ├── luis.json
│ │ ├── mafalda.json
│ │ └── ruben.json
│ │
│ ├── app/
│ │ ├── database/
│ │ │ ├── db.py # Gere a ligação à base de dados
│ │ │ └── load_db_profiles.py # Funções para Visualizar, Criar, Atualizar e Apagar perfis na base de dados
│ │ │
│ │ ├── models/
│ │ │ └── profile.py # Modelos SQLAlchemy para a tabela "profiles"
│ │ │
│ │ ├── routers/ # Rotas principais da API
│ │ │ ├── chat.py # Endpoint /chat — interação com os gêmeos digitais
│ │ │ ├── profile.py # Endpoint /profiles — CRUD de perfis
│ │ │ └── web.py # Endpoint /web — interface HTML simples
│ │ │
│ │ └── schemas/
│ │ │ ├── chat.py Modelos Pydantic para validação do chatbot
│ │ │ ├── profile.py Modelos Pydantic para validação dos perfis
| | |
│ │ └── services/
| | | └── chatbot.py # Lógica do chatbot e geração de prompts personalizados
│ │ │
│ │ └── utils/
| | | ├── auth.py # Autenticação
| | | ├── langchain_interface.py # Interface com o modelo Gemini (execução do LLM)
│ │ | └── load_profiles.py # Carregamento automático de perfis JSON
│ 
├── smart_db_setup.py # Setup inicial da Base de dados e respetivas tabelas e dados
├── poetry.lock
├── pyproject.toml
└── README.md

```

# Requisitos
- **Python** 3.10+
- **Poetry**
- **PostgreSQL** (servidor local ou remoto)

## Instalar dependências com o Poetry
```bash
poetry install
```

## 🗄️ Configurar Base de Dados PostgreSQL

**Antes de executar o projeto, é necessário configurar a base de dados:**

1. **Instalar PostgreSQL** (se ainda não tiver)
2. **Configurar senha do admin** no ficheiro `smart_db_setup.py` (linha 28)
3. **Executar o setup da base de dados:**

```bash
python smart_db_setup.py
```

Este script irá automaticamente:
- ✅ Criar utilizador PostgreSQL (`chatbot_user`)
- ✅ Criar base de dados (`digital_twin`) 
- ✅ Criar tabelas necessárias
- ✅ Carregar perfis dos ficheiros JSON

**Nota:** Pode executar este comando várias vezes com segurança. Se a base de dados já existir, apenas verificará o estado.

## 🔑 Configurar API Key do Gemini

**Edite o arquivo `.env` e adicione sua API key:**
```bash
GOOGLE_API_KEY=sua_api_key_aqui
```

Para obter uma API key, visite: https://ai.google.dev/

**Importante:** O arquivo `.env` é ignorado pelo Git para proteger sua API key.

## Correr Projeto

**Após configurar a base de dados:**

```bash
poetry run uvicorn src.api:app --reload
```
## Aceder ao Chat na Web
http://localhost:8000/web

