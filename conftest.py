import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Configurar a URL do banco de testes
os.environ["DATABASE_URL"] = "postgresql://test_user:test_password@localhost:5433/test_db"

from main import app, Base, get_db, ProdutoDB

# Engine de teste conectando no banco do docker-compose db_test
engine_test = create_engine(os.environ["DATABASE_URL"])
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

@pytest.fixture(scope="function")
def db_session():
    """Cria uma nova sessão de banco de dados para cada teste."""
    # Cria as tabelas
    Base.metadata.create_all(bind=engine_test)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Destrói as tabelas no final de cada teste para garantir isolamento
        Base.metadata.drop_all(bind=engine_test)

@pytest.fixture(scope="function")
def client(db_session):
    """Fixture que injeta a dependência do banco e retorna o TestClient."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
        
    # Limpa os overrides
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def produto_existente(db_session):
    """Fixture auxiliar que já cria um produto no banco para facilitar os testes."""
    produto = ProdutoDB(
        nome="Produto Teste Fixture",
        preco=49.90,
        estoque=10,
        ativo=True
    )
    db_session.add(produto)
    db_session.commit()
    db_session.refresh(produto)
    return produto
