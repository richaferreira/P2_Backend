
Este é o meu projeto para a atividade avaliativa de Desenvolvimento de APIs com FastAPI.
Eu construí uma API para gerenciar produtos de um pequeno e-commerce, focando bastante em testes automatizados com Pytest rodando contra um banco de dados real PostgreSQL via Docker.

##Como subir o banco de teste com Docker

Para iniciar a infraestrutura e rodar os bancos de dados (tanto o de desenvolvimento quanto o de testes), basta executar o comando abaixo na raiz do projeto:

```bash
docker-compose up -d db_test
```

> **Nota:** Eu configurei o `docker-compose.yml` com dois bancos separados, um na porta 5432 (dev) e outro na porta 5433 (testes). O banco de testes é totalmente descartável e não possui volumes persistentes, o que garante que sempre tenhamos um ambiente limpo.

##Como executar os testes

Depois de subir o banco de testes, você pode rodar a suíte de testes com cobertura usando o seguinte comando:

```bash
pytest --cov=main -v
```

##Saída esperada do Pytest

Quando você rodar os testes, a saída no terminal será parecida com essa:

```text
============================= test session starts ==============================
collected 14 items

tests/test_produtos.py::test_listar_produtos_banco_vazio PASSED          [  7%]
tests/test_produtos.py::test_criar_produto_persistencia PASSED           [ 14%]
tests/test_produtos.py::test_criar_produto_aparece_na_listagem PASSED    [ 21%]
tests/test_produtos.py::test_buscar_produto_sucesso PASSED               [ 28%]
tests/test_produtos.py::test_buscar_produto_inexistente PASSED           [ 35%]
tests/test_produtos.py::test_deletar_produto_sucesso PASSED              [ 42%]
tests/test_produtos.py::test_deletar_produto_confirmar_remocao PASSED    [ 50%]
tests/test_produtos.py::test_deletar_produto_inexistente PASSED          [ 57%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload_invalido0] PASSED [ 64%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload_invalido1] PASSED [ 71%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload_invalido2] PASSED [ 78%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload_invalido3] PASSED [ 85%]
tests/test_produtos.py::test_isolamento_banco_1 PASSED                   [ 92%]
tests/test_produtos.py::test_isolamento_banco_2 PASSED                   [100%]

----------- coverage: platform linux, python 3.11.0-final-0 -----------
Name      Stmts   Miss  Cover
-----------------------------
main.py      43      0   100%
-----------------------------
TOTAL        43      0   100%

============================== 14 passed in 1.25s ==============================
```

## Como funciona o isolamento entre testes

Para garantir que um teste não suje o banco de dados do outro, eu configurei uma **fixture** no arquivo `conftest.py`.

Funciona assim:
1. Antes de cada teste (escopo `function`), a fixture `db_session` usa o comando `Base.metadata.create_all` para criar todas as tabelas no banco de testes zeradas.
2. Ela injeta essa sessão de banco limpa para o `TestClient` usando o `app.dependency_overrides`.
3. O teste roda e faz o que precisa fazer.
4. Depois que o teste termina (na parte de *teardown* após o `yield`), a fixture roda o comando `Base.metadata.drop_all`, que apaga todas as tabelas e dados que foram criados.

Isso significa que, independentemente da ordem que os testes rodam, cada um deles sempre encontra um banco de dados novinho em folha, evitando falsos positivos e problemas de estado compartilhado.

Boa correção! 
