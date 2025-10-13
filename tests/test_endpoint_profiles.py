import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from src.api import app
from src.app.database.db import get_db

HEADERS = {"Authorization": "Bearer private"}

sample_profile = {
    "nome": "EndpointTestUser",
    "idade": 28,
    "formacao": ["Licenciatura em Informatica"],
    "experiencia": [{"empresa": "ABC Corp", "cargo": "Dev", "duracao": "2 anos"}],
    "habilidades": ["Python", "SQL"],
    "objetivos": "Crescer na área",
    "hobbies": ["Futebol", "Leitura"]
}

@pytest.fixture
def client(override_get_db):
    """Cliente de teste que usa a base digital_twin_test."""
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def create_profile(client, db_session):
    # Limpa profile antigo
    db_session.execute(text("DELETE FROM profiles WHERE nome='EndpointTestUser'"))
    db_session.commit()

    response = client.post("/profiles/", json=sample_profile, headers=HEADERS)
    assert response.status_code == 201
    return response

def test_create_profile(client):
    """Testa a criação de um novo perfil."""
    response = client.post("/profiles/", json=sample_profile, headers=HEADERS)
    assert response.status_code == 201
    data = response.json()
    assert sample_profile["nome"] in data["msg"]

def test_get_profile(client):
    """Testa a obtenção de um perfil específico."""
    # Primeiro cria o perfil
    client.post("/profiles/", json=sample_profile, headers=HEADERS)
    
    # Depois tenta obter o perfil
    response = client.get(f"/profiles/{sample_profile['nome']}", headers=HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert data["nome"] == sample_profile["nome"]
    assert data["idade"] == sample_profile["idade"]
    assert data["formacao"] == sample_profile["formacao"]
    assert data["habilidades"] == sample_profile["habilidades"]

def test_update_profile(create_profile, client):
    """Testa a atualização de um perfil existente."""
    update_data = {"idade": 30, "habilidades": ["Python", "SQL", "FastAPI"]}
    response = client.put(f"/profiles/{sample_profile['nome']}", json=update_data, headers=HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert "atualizado com sucesso" in data["msg"]
    
    # Verifica se as alterações foram aplicadas
    get_response = client.get(f"/profiles/{sample_profile['nome']}", headers=HEADERS)
    assert get_response.status_code == 200
    updated_profile = get_response.json()
    assert updated_profile["idade"] == 30
    assert "FastAPI" in updated_profile["habilidades"]

def test_delete_profile(create_profile, client):
    """Testa a eliminação de um perfil."""
    response = client.delete(f"/profiles/{sample_profile['nome']}", headers=HEADERS)
    assert response.status_code == 204
    
    # Verifica se o perfil foi realmente eliminado
    get_response = client.get(f"/profiles/{sample_profile['nome']}", headers=HEADERS)
    assert get_response.status_code == 404

def test_list_profiles(client):
    """Testa a listagem de todos os perfis."""
    # Cria um perfil primeiro
    client.post("/profiles/", json=sample_profile, headers=HEADERS)
    
    # Lista os perfis
    response = client.get("/profiles/", headers=HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert sample_profile["nome"] in data

def test_get_nonexistent_profile(client):
    """Testa a obtenção de um perfil que não existe."""
    response = client.get("/profiles/PerfilInexistente", headers=HEADERS)
    assert response.status_code == 404
    data = response.json()
    assert "não encontrado" in data["detail"]

def test_update_nonexistent_profile(client):
    """Testa a atualização de um perfil que não existe."""
    update_data = {"idade": 30}
    response = client.put("/profiles/PerfilInexistente", json=update_data, headers=HEADERS)
    assert response.status_code == 404
    data = response.json()
    assert "não encontrado" in data["detail"]

def test_delete_nonexistent_profile(client):
    """Testa a eliminação de um perfil que não existe."""
    response = client.delete("/profiles/PerfilInexistente", headers=HEADERS)
    assert response.status_code == 404
    data = response.json()
    assert "não encontrado" in data["detail"]

def test_create_duplicate_profile(client):
    """Testa a criação de um perfil duplicado."""
    # Cria o perfil pela primeira vez
    client.post("/profiles/", json=sample_profile, headers=HEADERS)
    # Tenta criar novamente o mesmo perfil
    response = client.post("/profiles/", json=sample_profile, headers=HEADERS)
    assert response.status_code == 400
    data = response.json()
    assert "já existe" in data["detail"]

