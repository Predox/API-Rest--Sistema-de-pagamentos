import pytest


@pytest.mark.django_db
def test_criar_produto(api_client):
    payload = {
        "sku": "PROD-001",
        "descricao": "Produto de Teste",
        "ativo": True,
    }

    response = api_client.post("/api/produtos/", payload, format="json")

    assert response.status_code == 201
    assert response.data["sku"] == payload["sku"]
    assert response.data["descricao"] == payload["descricao"]


@pytest.mark.django_db
def test_criar_condicao_pagamento(api_client):
    payload = {
        "descricao": "À vista",
        "dias": 1,
        "ativo": True,
    }

    response = api_client.post("/api/condicoes-pagamento/", payload, format="json")

    assert response.status_code == 201
    assert response.data["descricao"] == payload["descricao"]
    assert response.data["dias"] == payload["dias"]
