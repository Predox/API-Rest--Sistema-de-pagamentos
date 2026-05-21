from django.contrib import admin

from core.models import (
    Cliente,
    CondicaoPagamento,
    HistoricoPrecoCliente,
    ItemVenda,
    NotificacaoPreco,
    PrecoCliente,
    Produto,
    Venda,
)


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ["cnpj", "razao_social", "email", "ativo", "created_at"]
    search_fields = ["cnpj", "razao_social", "email"]
    list_filter = ["ativo"]


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ["sku", "descricao", "ativo", "created_at"]
    search_fields = ["sku", "descricao"]
    list_filter = ["ativo"]


@admin.register(CondicaoPagamento)
class CondicaoPagamentoAdmin(admin.ModelAdmin):
    list_display = ["descricao", "dias", "ativo"]
    search_fields = ["descricao"]
    list_filter = ["ativo"]


@admin.register(PrecoCliente)
class PrecoClienteAdmin(admin.ModelAdmin):
    list_display = [
        "cliente",
        "produto",
        "condicao_pagamento",
        "preco",
        "data_inicio",
        "data_fim",
        "ativo",
    ]
    search_fields = ["cliente__razao_social", "cliente__cnpj", "produto__descricao", "produto__sku"]
    list_filter = ["ativo", "condicao_pagamento"]


@admin.register(HistoricoPrecoCliente)
class HistoricoPrecoClienteAdmin(admin.ModelAdmin):
    list_display = ["preco_cliente", "preco_anterior", "preco_novo", "alterado_em"]
    search_fields = ["preco_cliente__cliente__razao_social", "preco_cliente__produto__descricao"]


class ItemVendaInline(admin.TabularInline):
    model = ItemVenda
    extra = 0
    readonly_fields = ["subtotal"]


@admin.register(Venda)
class VendaAdmin(admin.ModelAdmin):
    list_display = ["id", "cliente", "condicao_pagamento", "data_venda", "valor_total"]
    search_fields = ["cliente__razao_social", "cliente__cnpj"]
    list_filter = ["condicao_pagamento", "data_venda"]
    inlines = [ItemVendaInline]


@admin.register(ItemVenda)
class ItemVendaAdmin(admin.ModelAdmin):
    list_display = ["venda", "produto", "quantidade", "preco_unitario", "subtotal"]
    search_fields = ["venda__cliente__razao_social", "produto__descricao", "produto__sku"]


@admin.register(NotificacaoPreco)
class NotificacaoPrecoAdmin(admin.ModelAdmin):
    list_display = ["cliente", "produto", "preco_pago", "preco_atual", "status", "created_at", "sent_at"]
    search_fields = ["cliente__razao_social", "produto__descricao", "mensagem"]
    list_filter = ["status", "created_at"]
