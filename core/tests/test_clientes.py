import pytest


@pytest.mark.django_db
def test_criar_cliente(api_client):
    payload = {
        "cnpj": "11222333000181",
        "razao_social": "Nova Empresa LTDA",
        "email": "contato@nova.com",
        "ativo": True,
    }

    response = api_client.post("/api/clientes/", payload, format="json")

    assert response.status_code == 201
    assert response.data["cnpj"] == payload["cnpj"]
    assert response.data["razao_social"] == payload["razao_social"]
