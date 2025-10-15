# Digital Twin Chatbot

![Platform](https://img.shields.io/badge/platform-Cross--Platform-blue)
![Language](https://img.shields.io/badge/language-Python-lightgrey)
![Docker](https://img.shields.io/badge/Docker-Supported-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.118+-green)

Chatbot em Python que simula um "digital twin" de uma pessoa com base nos dados do perfil dessa pessoa. O projeto utiliza FastAPI, PostgreSQL e integração com Google Gemini AI.


## 🏗️ Estrutura do Projeto

```text
.
├── README.md                    # Documentação principal
├── DOCKER_GUIDE.md             # Guia completo para Docker
├── pyproject.toml              # Configuração Poetry e dependências
├── docker-compose.yml          # Orquestração dos serviços
├── Dockerfile                  # Imagem da aplicação
├── init-db.sql                 # Script de inicialização do banco
├── smart_db_setup.py           # Setup da base de dados
├── start.sh                    # Script de inicialização Docker
│
├── src/
│   ├── api.py                  # Ponto de entrada da aplicação FastAPI
│   │
│   ├── profiles/               # Perfis JSON dos digitais twins
│   │   ├── joao.json
│   │   ├── luis.json
│   │   ├── mafalda.json
│   │   └── ruben.json
│   │
│   └── app/
│       ├── database/
│       │   ├── __init__.py
│       │   ├── db.py           # Gestão da ligação à base de dados
│       │   └── load_bd_profiles.py # CRUD operations para perfis
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   └── profile.py      # Modelos SQLAlchemy
│       │
│       ├── routers/            # Endpoints da API
│       │   ├── __init__.py
│       │   ├── chat.py         # /chat - interação com digital twins
│       │   ├── profile.py      # /profiles - CRUD de perfis
│       │   └── web.py          # /web - interface HTML
│       │
│       ├── schemas/            # Modelos Pydantic para validação
│       │   ├── __init__.py
│       │   ├── chat.py
│       │   └── profile.py
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   └── chatbot.py      # Lógica do chatbot
│       │
│       └── utils/
│           ├── __init__.py
│           ├── auth.py         # Autenticação
│           ├── langchain_interface.py # Interface Gemini AI
│           ├── load_profiles.py # Carregamento de perfis JSON
│           └── prompts.py      # Templates de prompts
│
└── tests/                      # Testes automatizados
    ├── __init__.py
    ├── conftest.py
    ├── test_crud_profiles.py
    ├── test_db_connection.py
    └── test_endpoint_profiles.py
```

## 🚀 Opções de Execução

### 🐳 Opção 1: Docker (Recomendado)

**Executar com Docker Compose:**
```bash
docker-compose up --build
```

**Acessar a aplicação:**
- **Interface Web**: http://localhost:8000/web
- **Documentação da API**: http://localhost:8000/docs

> 📖 Para instruções detalhadas sobre Docker, consulte [DOCKER_GUIDE.md](DOCKER_GUIDE.md)

### 🐍 Opção 2: Desenvolvimento Local

## Requisitos
- **Python** 3.9+
- **Poetry**
- **PostgreSQL** (servidor local ou remoto)

### 1. Instalar Dependências
```bash
poetry install
```

### 2. 🗄️ Configurar Base de Dados PostgreSQL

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

### 3. 🔑 Configurar API Key do Gemini

**O arquivo `.env` já contém a configuração da API key do Gemini.**

Para obter uma nova API key (se necessário), visite: https://ai.google.dev/

### 4. Executar a Aplicação

```bash
poetry run uvicorn src.api:app --reload
```

### 5. Acessar a Aplicação
- **Interface Web**: http://localhost:8000/web
- **Documentação da API**: http://localhost:8000/docs
