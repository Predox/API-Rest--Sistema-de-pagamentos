from django.db import IntegrityError, transaction
from django.utils import timezone

from config.celery import app
from core.models import ItemVenda, NotificacaoPreco, PrecoCliente


@app.task
def verificar_preco_menor_para_cliente(preco_cliente_id):
    preco_cliente = (
        PrecoCliente.objects.select_related("cliente", "produto")
        .filter(pk=preco_cliente_id, ativo=True)
        .first()
    )
    if not preco_cliente:
        return 0

    itens = ItemVenda.objects.select_related("venda", "produto").filter(
        venda__cliente=preco_cliente.cliente,
        produto=preco_cliente.produto,
        preco_unitario__gt=preco_cliente.preco,
    )

    notificacoes_enviadas = 0
    for item in itens:
        mensagem = (
            f"Olá, {preco_cliente.cliente.razao_social}. "
            f"O produto {preco_cliente.produto.descricao} que você comprou por "
            f"R$ {item.preco_unitario} agora está sendo vendido por R$ {preco_cliente.preco}."
        )

        try:
            with transaction.atomic():
                notificacao, criada = NotificacaoPreco.objects.get_or_create(
                    item_venda=item,
                    preco_atual=preco_cliente.preco,
                    defaults={
                        "cliente": preco_cliente.cliente,
                        "produto": preco_cliente.produto,
                        "preco_pago": item.preco_unitario,
                        "mensagem": mensagem,
                    },
                )
        except IntegrityError:
            continue

        if criada or notificacao.status != NotificacaoPreco.Status.ENVIADA:
            print(mensagem)
            notificacao.status = NotificacaoPreco.Status.ENVIADA
            notificacao.sent_at = timezone.now()
            notificacao.save(update_fields=["status", "sent_at"])
            notificacoes_enviadas += 1

    return notificacoes_enviadas
