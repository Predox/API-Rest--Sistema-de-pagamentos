from decimal import Decimal

import pytest

from core.models import ItemVenda, Venda


def criar_cenario_relatorio(cliente, produto, condicao_pagamento):
    venda = Venda.objects.create(
        cliente=cliente,
        condicao_pagamento=condicao_pagamento,
        data_venda="2026-03-01",
    )
    ItemVenda.objects.create(
        venda=venda,
        produto=produto,
        quantidade=Decimal("2.00"),
        preco_unitario=Decimal("15.00"),
        subtotal=Decimal("30.00"),
    )
    venda.valor_total = Decimal("30.00")
    venda.save()


@pytest.mark.django_db
def test_buscar_relatorio_por_cnpj(api_client, cliente, produto, condicao_pagamento):
    criar_cenario_relatorio(cliente, produto, condicao_pagamento)

    response = api_client.get(f"/api/relatorios/vendas-cliente/?cnpj={cliente.cnpj}")

    assert response.status_code == 200
    assert response.data["cliente"]["cnpj"] == cliente.cnpj
    assert len(response.data["vendas"]) == 1
    assert response.data["produtos_comprados"][0]["produto_id"] == produto.id


@pytest.mark.django_db
def test_buscar_relatorio_por_razao_social(api_client, cliente, produto, condicao_pagamento):
    criar_cenario_relatorio(cliente, produto, condicao_pagamento)

    response = api_client.get("/api/relatorios/vendas-cliente/?razao_social=Cliente Exemplo")

    assert response.status_code == 200
    assert response.data["cliente"]["razao_social"] == cliente.razao_social
    assert response.data["valor_total_geral"] == Decimal("30.00")
