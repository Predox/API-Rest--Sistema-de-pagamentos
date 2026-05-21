from django.db.models import Sum
from rest_framework.exceptions import ValidationError

from core.models import Cliente, ItemVenda


class RelatorioClienteService:
    @staticmethod
    def obter_relatorio(cnpj=None, razao_social=None):
        if not cnpj and not razao_social:
            raise ValidationError("Informe cnpj ou razao_social para consultar o relatório.")

        clientes = Cliente.objects.prefetch_related(
            "vendas__itens__produto",
            "vendas__condicao_pagamento",
        )
        if cnpj:
            clientes = clientes.filter(cnpj=cnpj)
        if razao_social:
            clientes = clientes.filter(razao_social__icontains=razao_social)

        cliente = clientes.first()
        if not cliente:
            raise ValidationError("Cliente não encontrado para os filtros informados.")

        vendas = []
        for venda in cliente.vendas.all():
            vendas.append(
                {
                    "id": venda.id,
                    "data_venda": venda.data_venda,
                    "valor_total": venda.valor_total,
                    "condicao_pagamento": {
                        "id": venda.condicao_pagamento_id,
                        "descricao": venda.condicao_pagamento.descricao,
                        "dias": venda.condicao_pagamento.dias,
                    },
                    "itens": [
                        {
                            "id": item.id,
                            "produto": {
                                "id": item.produto_id,
                                "sku": item.produto.sku,
                                "descricao": item.produto.descricao,
                            },
                            "quantidade": item.quantidade,
                            "preco_unitario": item.preco_unitario,
                            "subtotal": item.subtotal,
                        }
                        for item in venda.itens.all()
                    ],
                }
            )

        produtos = (
            ItemVenda.objects.filter(venda__cliente=cliente)
            .values("produto_id", "produto__sku", "produto__descricao")
            .annotate(
                quantidade_total=Sum("quantidade"),
                valor_total_gasto=Sum("subtotal"),
            )
            .order_by("produto__descricao")
        )

        return {
            "cliente": {
                "id": cliente.id,
                "cnpj": cliente.cnpj,
                "razao_social": cliente.razao_social,
                "email": cliente.email,
            },
            "vendas": vendas,
            "produtos_comprados": [
                {
                    "produto_id": item["produto_id"],
                    "sku": item["produto__sku"],
                    "descricao": item["produto__descricao"],
                    "quantidade_total": item["quantidade_total"],
                    "valor_total_gasto": item["valor_total_gasto"],
                }
                for item in produtos
            ],
            "valor_total_geral": sum(venda.valor_total for venda in cliente.vendas.all()),
        }
