import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.app.models.profile import Base
from src.app.database.db import get_db

DB_USER="chatbot_user"
DB_PASSWORD="chatbot_user"
DB_HOST="localhost"
DB_PORT=5432
DB_NAME="digital_twin_test"

TEST_DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)  # cria tabelas na base de teste
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)  # apaga tabelas após o teste

@pytest.fixture(scope="function")
def override_get_db(db_session):
    """Substitui get_db para usar apenas a base de teste."""
    def _override_get_db():
        try:
            yield db_session
        finally:
            pass
    return _override_get_db
