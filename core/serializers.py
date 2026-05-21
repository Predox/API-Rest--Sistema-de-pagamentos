from rest_framework import serializers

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
from core.services.preco_service import PrecoClienteService
from core.services.venda_service import ItemVendaService, VendaService


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]

    def validate_cnpj(self, value):
        if not value.isdigit() or len(value) != 14:
            raise serializers.ValidationError("O CNPJ deve conter exatamente 14 números.")
        return value


class ProdutoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produto
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]


class CondicaoPagamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CondicaoPagamento
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]

    def validate_dias(self, value):
        if value <= 0:
            raise serializers.ValidationError("A quantidade de dias deve ser maior que zero.")
        return value


class HistoricoPrecoClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistoricoPrecoCliente
        fields = "__all__"
        read_only_fields = ["alterado_em"]


class PrecoClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrecoCliente
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]

    def validate(self, attrs):
        instance = getattr(self, "instance", None)
        data_inicio = attrs.get("data_inicio", getattr(instance, "data_inicio", None))
        data_fim = attrs.get("data_fim", getattr(instance, "data_fim", None))

        if data_fim and data_inicio and data_fim < data_inicio:
            raise serializers.ValidationError("data_fim não pode ser anterior à data_inicio.")

        PrecoClienteService.validar_preco_ativo_unico(attrs, instance=instance)
        return attrs

    def create(self, validated_data):
        return PrecoClienteService.criar_preco(validated_data)

    def update(self, instance, validated_data):
        return PrecoClienteService.atualizar_preco(instance, validated_data)


class ItemVendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemVenda
        fields = "__all__"
        read_only_fields = ["subtotal", "created_at", "updated_at"]

    def create(self, validated_data):
        return ItemVendaService.criar_item(validated_data)

    def update(self, instance, validated_data):
        return ItemVendaService.atualizar_item(instance, validated_data)


class ItemVendaResumoSerializer(serializers.ModelSerializer):
    produto_descricao = serializers.CharField(source="produto.descricao", read_only=True)
    produto_sku = serializers.CharField(source="produto.sku", read_only=True)

    class Meta:
        model = ItemVenda
        fields = [
            "id",
            "produto",
            "produto_sku",
            "produto_descricao",
            "quantidade",
            "preco_unitario",
            "subtotal",
        ]
        read_only_fields = ["subtotal"]


class VendaSerializer(serializers.ModelSerializer):
    itens = ItemVendaResumoSerializer(many=True, required=False)

    class Meta:
        model = Venda
        fields = "__all__"
        read_only_fields = ["valor_total", "created_at", "updated_at"]

    def create(self, validated_data):
        return VendaService.criar_venda(validated_data)

    def update(self, instance, validated_data):
        return VendaService.atualizar_venda(instance, validated_data)


class NotificacaoPrecoSerializer(serializers.ModelSerializer):
    cliente_razao_social = serializers.CharField(source="cliente.razao_social", read_only=True)
    produto_descricao = serializers.CharField(source="produto.descricao", read_only=True)

    class Meta:
        model = NotificacaoPreco
        fields = "__all__"
        read_only_fields = [
            "cliente",
            "produto",
            "item_venda",
            "preco_pago",
            "preco_atual",
            "mensagem",
            "status",
            "created_at",
            "sent_at",
        ]
