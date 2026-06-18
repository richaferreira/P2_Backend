import pytest

def test_listar_produtos_banco_vazio(client):
    """Verifica se a listagem retorna vazia quando não há produtos."""
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []

def test_criar_produto_persistencia(client):
    """Verifica se o produto é criado e os dados retornam corretamente."""
    payload = {
        "nome": "Notebook",
        "preco": 3500.00,
        "estoque": 5,
        "ativo": True
    }
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["nome"] == "Notebook"
    assert data["preco"] == 3500.00

def test_criar_produto_aparece_na_listagem(client):
    """Verifica se o produto recém-criado aparece na listagem."""
    payload = {
        "nome": "Mouse",
        "preco": 50.00,
        "estoque": 20,
        "ativo": True
    }
    client.post("/produtos", json=payload)
    
    response = client.get("/produtos")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["nome"] == "Mouse"

def test_buscar_produto_sucesso(client, produto_existente):
    """Verifica a busca de um produto existente pelo ID."""
    response = client.get(f"/produtos/{produto_existente.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == produto_existente.id
    assert data["nome"] == produto_existente.nome

def test_buscar_produto_inexistente(client):
    """Verifica o retorno 404 ao buscar um ID que não existe."""
    response = client.get("/produtos/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Produto não encontrado"

def test_deletar_produto_sucesso(client, produto_existente):
    """Verifica se um produto é deletado corretamente (retorna 204)."""
    response = client.delete(f"/produtos/{produto_existente.id}")
    assert response.status_code == 204

def test_deletar_produto_confirmar_remocao(client, produto_existente):
    """Verifica se após deletar, um GET subsequente retorna 404."""
    client.delete(f"/produtos/{produto_existente.id}")
    
    response = client.get(f"/produtos/{produto_existente.id}")
    assert response.status_code == 404

def test_deletar_produto_inexistente(client):
    """Verifica o retorno 404 ao tentar deletar um ID que não existe."""
    response = client.delete("/produtos/999")
    assert response.status_code == 404

@pytest.mark.parametrize("payload_invalido", [
    {"nome": "", "preco": 10.0},  # Nome vazio (se min_length=1)
    {"nome": "Teclado", "preco": -5.0},  # Preço negativo
    {"nome": "Monitor", "preco": 0},  # Preço zero
    {"nome": "Cadeira", "preco": 100.0, "estoque": -1},  # Estoque negativo
])
def test_criar_produto_payload_invalido(client, payload_invalido):
    """Testa vários payloads inválidos que devem retornar erro 422."""
    response = client.post("/produtos", json=payload_invalido)
    assert response.status_code == 422

def test_isolamento_banco_1(client):
    """Primeiro teste para validar isolamento. Cria um produto."""
    response = client.post("/produtos", json={"nome": "Teste Isolamento", "preco": 10.0})
    assert response.status_code == 201

def test_isolamento_banco_2(client):
    """Segundo teste para validar isolamento. O banco deve estar vazio novamente."""
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []  # Garante que o produto do teste anterior não vazou
