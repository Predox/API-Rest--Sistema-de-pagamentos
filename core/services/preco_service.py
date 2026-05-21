from django.db import transaction
from rest_framework import serializers

from core.models import HistoricoPrecoCliente, PrecoCliente


class PrecoClienteService:
    @staticmethod
    def validar_preco_ativo_unico(data, instance=None):
        ativo = data.get("ativo", getattr(instance, "ativo", True))
        if not ativo:
            return

        cliente = data.get("cliente", getattr(instance, "cliente", None))
        produto = data.get("produto", getattr(instance, "produto", None))
        condicao = data.get("condicao_pagamento", getattr(instance, "condicao_pagamento", None))

        if not all([cliente, produto, condicao]):
            return

        queryset = PrecoCliente.objects.filter(
            cliente=cliente,
            produto=produto,
            condicao_pagamento=condicao,
            ativo=True,
        )
        if instance:
            queryset = queryset.exclude(pk=instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Já existe um preço ativo para este cliente, produto e condição de pagamento."
            )

    @staticmethod
    @transaction.atomic
    def criar_preco(validated_data):
        return PrecoCliente.objects.create(**validated_data)

    @staticmethod
    @transaction.atomic
    def atualizar_preco(instance, validated_data):
        preco_anterior = instance.preco

        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()

        if preco_anterior != instance.preco:
            HistoricoPrecoCliente.objects.create(
                preco_cliente=instance,
                preco_anterior=preco_anterior,
                preco_novo=instance.preco,
                observacao="Alteração de preço via API.",
            )

        return instance
