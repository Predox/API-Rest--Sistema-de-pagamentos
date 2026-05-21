from rest_framework import mixins, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from core.filters import (
    ClienteFilter,
    ItemVendaFilter,
    PrecoClienteFilter,
    ProdutoFilter,
    VendaFilter,
)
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
from core.serializers import (
    ClienteSerializer,
    CondicaoPagamentoSerializer,
    HistoricoPrecoClienteSerializer,
    ItemVendaSerializer,
    NotificacaoPrecoSerializer,
    PrecoClienteSerializer,
    ProdutoSerializer,
    VendaSerializer,
)
from core.services.relatorio_service import RelatorioClienteService
from core.services.venda_service import ItemVendaService


class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filterset_class = ClienteFilter
    search_fields = ["cnpj", "razao_social"]
    ordering_fields = ["razao_social", "created_at"]


class ProdutoViewSet(viewsets.ModelViewSet):
    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer
    filterset_class = ProdutoFilter
    search_fields = ["sku", "descricao"]
    ordering_fields = ["descricao", "created_at"]


class CondicaoPagamentoViewSet(viewsets.ModelViewSet):
    queryset = CondicaoPagamento.objects.all()
    serializer_class = CondicaoPagamentoSerializer
    filterset_fields = ["ativo", "dias"]
    search_fields = ["descricao"]
    ordering_fields = ["dias", "descricao"]


class PrecoClienteViewSet(viewsets.ModelViewSet):
    queryset = PrecoCliente.objects.select_related(
        "cliente",
        "produto",
        "condicao_pagamento",
    )
    serializer_class = PrecoClienteSerializer
    filterset_class = PrecoClienteFilter
    ordering_fields = ["preco", "data_inicio", "created_at"]


class HistoricoPrecoClienteViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = HistoricoPrecoCliente.objects.select_related("preco_cliente")
    serializer_class = HistoricoPrecoClienteSerializer
    filterset_fields = ["preco_cliente"]


class VendaViewSet(viewsets.ModelViewSet):
    queryset = Venda.objects.select_related("cliente", "condicao_pagamento").prefetch_related(
        "itens__produto"
    )
    serializer_class = VendaSerializer
    filterset_class = VendaFilter
    ordering_fields = ["data_venda", "valor_total", "created_at"]


class ItemVendaViewSet(viewsets.ModelViewSet):
    queryset = ItemVenda.objects.select_related("venda", "produto", "venda__cliente")
    serializer_class = ItemVendaSerializer
    filterset_class = ItemVendaFilter
    ordering_fields = ["created_at", "subtotal"]

    def perform_destroy(self, instance):
        ItemVendaService.excluir_item(instance)


class NotificacaoPrecoViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = NotificacaoPreco.objects.select_related("cliente", "produto", "item_venda")
    serializer_class = NotificacaoPrecoSerializer
    filterset_fields = ["cliente", "produto", "status"]
    ordering_fields = ["created_at", "sent_at"]


class RelatorioVendasClienteView(APIView):
    def get(self, request):
        relatorio = RelatorioClienteService.obter_relatorio(
            cnpj=request.query_params.get("cnpj"),
            razao_social=request.query_params.get("razao_social"),
        )
        return Response(relatorio)
