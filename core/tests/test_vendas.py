from decimal import Decimal

import pytest

from core.models import ItemVenda, Venda


@pytest.mark.django_db
def test_criar_venda_com_itens_e_calcular_total(
    api_client,
    cliente,
    produto,
    produto_b,
    condicao_pagamento,
):
    payload = {
        "cliente": cliente.id,
        "condicao_pagamento": condicao_pagamento.id,
        "data_venda": "2026-02-01",
        "itens": [
            {"produto": produto.id, "quantidade": "2.00", "preco_unitario": "10.00"},
            {"produto": produto_b.id, "quantidade": "1.00", "preco_unitario": "25.50"},
        ],
    }

    response = api_client.post("/api/vendas/", payload, format="json")

    assert response.status_code == 201
    venda = Venda.objects.get(pk=response.data["id"])
    assert venda.itens.count() == 2
    assert venda.valor_total == Decimal("45.50")


@pytest.mark.django_db
def test_calcular_subtotal_do_item(api_client, cliente, produto, condicao_pagamento):
    venda = Venda.objects.create(cliente=cliente, condicao_pagamento=condicao_pagamento)
    payload = {
        "venda": venda.id,
        "produto": produto.id,
        "quantidade": "3.00",
        "preco_unitario": "12.00",
    }

    response = api_client.post("/api/itens-venda/", payload, format="json")

    assert response.status_code == 201
    item = ItemVenda.objects.get(pk=response.data["id"])
    assert item.subtotal == Decimal("36.00")


@pytest.mark.django_db
def test_atualizar_valor_total_da_venda(api_client, cliente, produto, condicao_pagamento):
    venda = Venda.objects.create(cliente=cliente, condicao_pagamento=condicao_pagamento)
    item = ItemVenda.objects.create(
        venda=venda,
        produto=produto,
        quantidade=Decimal("1.00"),
        preco_unitario=Decimal("20.00"),
        subtotal=Decimal("20.00"),
    )
    venda.valor_total = Decimal("20.00")
    venda.save()

    response = api_client.patch(
        f"/api/itens-venda/{item.id}/",
        {"quantidade": "2.00"},
        format="json",
    )

    venda.refresh_from_db()
    assert response.status_code == 200
    assert venda.valor_total == Decimal("40.00")
