from django.urls import include, path
from rest_framework.routers import DefaultRouter

from core.views import (
    ClienteViewSet,
    CondicaoPagamentoViewSet,
    HistoricoPrecoClienteViewSet,
    ItemVendaViewSet,
    NotificacaoPrecoViewSet,
    PrecoClienteViewSet,
    ProdutoViewSet,
    RelatorioVendasClienteView,
    VendaViewSet,
)

router = DefaultRouter()
router.register("clientes", ClienteViewSet)
router.register("produtos", ProdutoViewSet)
router.register("condicoes-pagamento", CondicaoPagamentoViewSet)
router.register("precos-clientes", PrecoClienteViewSet)
router.register("historicos-precos", HistoricoPrecoClienteViewSet)
router.register("vendas", VendaViewSet)
router.register("itens-venda", ItemVendaViewSet)
router.register("notificacoes", NotificacaoPrecoViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path(
        "relatorios/vendas-cliente/",
        RelatorioVendasClienteView.as_view(),
        name="relatorio-vendas-cliente",
    ),
]
