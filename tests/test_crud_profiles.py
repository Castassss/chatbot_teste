import pytest
from sqlalchemy.orm import Session
from src.app.models.profile import Profile
from src.app.schemas.profile import ProfileCreate, ProfileUpdate
from src.app.database.load_bd_profiles import (
    get_profile_by_name,
    get_all_profiles,
)
from src.app.routers.profile import get_profile

@pytest.fixture
def sample_profile_data():
    return {
        "nome": "TestUser",
        "idade": 30,
        "formacao": ["Licenciatura em Informatica"],
        "experiencia": [{"empresa": "ABC Corp", "cargo": "Dev", "duracao": "2017-2019"}],
        "habilidades": ["Python", "SQL"],
        "objetivos": "Aprender FastAPI",
        "hobbies": ["Futebol", "Leitura"],
    }

def test_create_profile(db_session: Session, sample_profile_data):
    # Criar novo profile
    profile = Profile(**sample_profile_data)
    db_session.add(profile)
    db_session.commit()
    db_session.refresh(profile)

    assert profile.id is not None
    assert profile.nome == "TestUser"
    assert profile.idade == 30
    assert profile.formacao == ["Licenciatura em Informatica"]

def test_read_profile(db_session: Session, sample_profile_data):
    # Inserir antes de ler
    profile = Profile(**sample_profile_data)
    db_session.add(profile)
    db_session.commit()

    fetched = get_profile_by_name(db_session, "TestUser")
    assert fetched is not None
    assert fetched.nome == "TestUser"
    assert fetched.habilidades == ["Python", "SQL"]

def test_list_profiles(db_session: Session, sample_profile_data):
    # Inserir múltiplos profiles
    profile1 = Profile(**sample_profile_data)
    profile2 = Profile(nome="User2")
    db_session.add_all([profile1, profile2])
    db_session.commit()

    all_profiles = get_all_profiles(db_session)
    nomes = [p.nome for p in all_profiles]
    assert "TestUser" in nomes
    assert "User2" in nomes

def test_update_profile(db_session: Session, sample_profile_data):
    profile = Profile(**sample_profile_data)
    db_session.add(profile)
    db_session.commit()
    db_session.refresh(profile)

    # Atualizar campos
    profile.idade = 35
    profile.habilidades = profile.habilidades + ["FastAPI"] 
    db_session.commit()
    db_session.refresh(profile)

    updated = get_profile_by_name(db_session, "TestUser")
    assert updated.idade == 35
    assert "FastAPI" in updated.habilidades

def test_delete_profile(db_session: Session, sample_profile_data):
    profile = Profile(**sample_profile_data)
    db_session.add(profile)
    db_session.commit()
    db_session.refresh(profile)

    db_session.delete(profile)
    db_session.commit()

    deleted = get_profile_by_name(db_session, "TestUser")
    assert deleted is None
