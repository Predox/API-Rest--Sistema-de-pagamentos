from decimal import Decimal

from django.db import transaction
from django.db.models import Sum

from core.models import ItemVenda, Venda


class VendaService:
    @staticmethod
    @transaction.atomic
    def criar_venda(validated_data):
        itens_data = validated_data.pop("itens", [])
        venda = Venda.objects.create(**validated_data)
        for item_data in itens_data:
            ItemVendaService.criar_item({**item_data, "venda": venda})
        VendaService.atualizar_total(venda)
        return venda

    @staticmethod
    @transaction.atomic
    def atualizar_venda(instance, validated_data):
        itens_data = validated_data.pop("itens", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()

        if itens_data is not None:
            instance.itens.all().delete()
            for item_data in itens_data:
                ItemVendaService.criar_item({**item_data, "venda": instance})

        VendaService.atualizar_total(instance)
        return instance

    @staticmethod
    def atualizar_total(venda):
        total = venda.itens.aggregate(total=Sum("subtotal"))["total"] or Decimal("0.00")
        venda.valor_total = total
        venda.save(update_fields=["valor_total", "updated_at"])
        return venda


class ItemVendaService:
    @staticmethod
    @transaction.atomic
    def criar_item(validated_data):
        quantidade = validated_data["quantidade"]
        preco_unitario = validated_data["preco_unitario"]
        item = ItemVenda.objects.create(
            **validated_data,
            subtotal=quantidade * preco_unitario,
        )
        VendaService.atualizar_total(item.venda)
        return item

    @staticmethod
    @transaction.atomic
    def atualizar_item(instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.subtotal = instance.quantidade * instance.preco_unitario
        instance.save()
        VendaService.atualizar_total(instance.venda)
        return instance

    @staticmethod
    @transaction.atomic
    def excluir_item(instance):
        venda = instance.venda
        instance.delete()
        VendaService.atualizar_total(venda)
