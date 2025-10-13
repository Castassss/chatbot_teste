from sqlalchemy import text


def test_database_connection(db_session):
    """Testa se a conexão com a base de dados de teste funciona."""
    result = db_session.execute(text("SELECT current_database()")).scalar()
    assert "test" in result.lower()  # Verifica se está a usar a base de teste

def test_database_query(db_session):
    """Testa uma query básica na base de dados de teste."""
    result = db_session.execute(text("SELECT 1")).scalar()
    assert result == 1
