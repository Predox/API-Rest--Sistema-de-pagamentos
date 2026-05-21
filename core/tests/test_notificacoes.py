from decimal import Decimal

import pytest

from core.models import ItemVenda, NotificacaoPreco, PrecoCliente, Venda


def criar_venda_com_item(cliente, produto, condicao_pagamento, preco_unitario):
    venda = Venda.objects.create(cliente=cliente, condicao_pagamento=condicao_pagamento)
    item = ItemVenda.objects.create(
        venda=venda,
        produto=produto,
        quantidade=Decimal("1.00"),
        preco_unitario=preco_unitario,
        subtotal=preco_unitario,
    )
    venda.valor_total = preco_unitario
    venda.save()
    return item


@pytest.mark.django_db(transaction=True)
def test_preco_menor_que_comprado_gera_notificacao(
    api_client,
    cliente,
    produto,
    condicao_pagamento,
    settings,
):
    settings.CELERY_TASK_ALWAYS_EAGER = True
    item = criar_venda_com_item(cliente, produto, condicao_pagamento, Decimal("100.00"))
    preco = PrecoCliente.objects.create(
        cliente=cliente,
        produto=produto,
        condicao_pagamento=condicao_pagamento,
        preco=Decimal("120.00"),
    )

    response = api_client.patch(
        f"/api/precos-clientes/{preco.id}/",
        {"preco": "80.00"},
        format="json",
    )

    assert response.status_code == 200
    notificacao = NotificacaoPreco.objects.get(item_venda=item, preco_atual=Decimal("80.00"))
    assert notificacao.status == NotificacaoPreco.Status.ENVIADA
    assert notificacao.sent_at is not None


@pytest.mark.django_db(transaction=True)
def test_preco_maior_que_comprado_nao_gera_notificacao(
    api_client,
    cliente,
    produto,
    condicao_pagamento,
    settings,
):
    settings.CELERY_TASK_ALWAYS_EAGER = True
    criar_venda_com_item(cliente, produto, condicao_pagamento, Decimal("100.00"))
    preco = PrecoCliente.objects.create(
        cliente=cliente,
        produto=produto,
        condicao_pagamento=condicao_pagamento,
        preco=Decimal("120.00"),
    )

    response = api_client.patch(
        f"/api/precos-clientes/{preco.id}/",
        {"preco": "110.00"},
        format="json",
    )

    assert response.status_code == 200
    assert NotificacaoPreco.objects.count() == 0
