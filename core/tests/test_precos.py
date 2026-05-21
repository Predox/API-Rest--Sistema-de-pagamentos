import pytest

from core.models import HistoricoPrecoCliente, PrecoCliente


@pytest.mark.django_db(transaction=True)
def test_criar_preco_por_cliente(api_client, cliente, produto, condicao_pagamento, settings):
    settings.CELERY_TASK_ALWAYS_EAGER = True
    payload = {
        "cliente": cliente.id,
        "produto": produto.id,
        "condicao_pagamento": condicao_pagamento.id,
        "preco": "100.00",
        "data_inicio": "2026-01-01",
        "ativo": True,
    }

    response = api_client.post("/api/precos-clientes/", payload, format="json")

    assert response.status_code == 201
    assert PrecoCliente.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_impedir_preco_duplicado_ativo(api_client, cliente, produto, condicao_pagamento, settings):
    settings.CELERY_TASK_ALWAYS_EAGER = True
    payload = {
        "cliente": cliente.id,
        "produto": produto.id,
        "condicao_pagamento": condicao_pagamento.id,
        "preco": "100.00",
        "data_inicio": "2026-01-01",
        "ativo": True,
    }

    primeira_resposta = api_client.post("/api/precos-clientes/", payload, format="json")
    segunda_resposta = api_client.post(
        "/api/precos-clientes/",
        {**payload, "preco": "90.00"},
        format="json",
    )

    assert primeira_resposta.status_code == 201
    assert segunda_resposta.status_code == 400
    assert PrecoCliente.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_alterar_preco_registra_historico(api_client, cliente, produto, condicao_pagamento, settings):
    settings.CELERY_TASK_ALWAYS_EAGER = True
    preco = PrecoCliente.objects.create(
        cliente=cliente,
        produto=produto,
        condicao_pagamento=condicao_pagamento,
        preco="100.00",
        data_inicio="2026-01-01",
    )

    response = api_client.patch(
        f"/api/precos-clientes/{preco.id}/",
        {"preco": "80.00"},
        format="json",
    )

    assert response.status_code == 200
    assert HistoricoPrecoCliente.objects.filter(preco_cliente=preco).count() == 1
