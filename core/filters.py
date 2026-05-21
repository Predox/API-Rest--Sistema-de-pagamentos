import django_filters

from core.models import Cliente, ItemVenda, PrecoCliente, Produto, Venda


class ClienteFilter(django_filters.FilterSet):
    razao_social = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Cliente
        fields = ["cnpj", "razao_social", "ativo"]


class ProdutoFilter(django_filters.FilterSet):
    descricao = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = Produto
        fields = ["sku", "descricao", "ativo"]


class PrecoClienteFilter(django_filters.FilterSet):
    class Meta:
        model = PrecoCliente
        fields = ["cliente", "produto", "condicao_pagamento", "ativo"]


class VendaFilter(django_filters.FilterSet):
    data_inicio = django_filters.DateFilter(field_name="data_venda", lookup_expr="gte")
    data_fim = django_filters.DateFilter(field_name="data_venda", lookup_expr="lte")

    class Meta:
        model = Venda
        fields = ["cliente", "condicao_pagamento", "data_inicio", "data_fim"]


class ItemVendaFilter(django_filters.FilterSet):
    class Meta:
        model = ItemVenda
        fields = ["venda", "produto"]
