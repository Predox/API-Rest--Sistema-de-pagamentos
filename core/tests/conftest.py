import pytest
from rest_framework.test import APIClient

from core.models import Cliente, CondicaoPagamento, Produto


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def cliente():
    return Cliente.objects.create(
        cnpj="12345678000190",
        razao_social="Cliente Exemplo LTDA",
        email="cliente@example.com",
    )


@pytest.fixture
def produto():
    return Produto.objects.create(sku="SKU-001", descricao="Produto A")


@pytest.fixture
def produto_b():
    return Produto.objects.create(sku="SKU-002", descricao="Produto B")


@pytest.fixture
def condicao_pagamento():
    return CondicaoPagamento.objects.create(descricao="30 dias", dias=30)
