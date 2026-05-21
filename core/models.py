from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Cliente(TimeStampedModel):
    cnpj = models.CharField(max_length=14, unique=True)
    razao_social = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["razao_social"]

    def __str__(self):
        return f"{self.razao_social} ({self.cnpj})"


class Produto(TimeStampedModel):
    sku = models.CharField(max_length=50, unique=True)
    descricao = models.CharField(max_length=255)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["descricao"]

    def __str__(self):
        return f"{self.sku} - {self.descricao}"


class CondicaoPagamento(TimeStampedModel):
    descricao = models.CharField(max_length=255)
    dias = models.PositiveIntegerField()
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["dias", "descricao"]

    def __str__(self):
        return f"{self.descricao} ({self.dias} dias)"


class PrecoCliente(TimeStampedModel):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="precos")
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name="precos_clientes")
    condicao_pagamento = models.ForeignKey(
        CondicaoPagamento,
        on_delete=models.CASCADE,
        related_name="precos_clientes",
    )
    preco = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    data_inicio = models.DateField(default=timezone.localdate)
    data_fim = models.DateField(blank=True, null=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["cliente__razao_social", "produto__descricao", "-data_inicio"]
        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "produto", "condicao_pagamento"],
                condition=Q(ativo=True),
                name="unique_preco_ativo_cliente_produto_condicao",
            )
        ]

    def __str__(self):
        return f"{self.cliente} | {self.produto} | R$ {self.preco}"


class HistoricoPrecoCliente(models.Model):
    preco_cliente = models.ForeignKey(
        PrecoCliente,
        on_delete=models.CASCADE,
        related_name="historicos",
    )
    preco_anterior = models.DecimalField(max_digits=10, decimal_places=2)
    preco_novo = models.DecimalField(max_digits=10, decimal_places=2)
    alterado_em = models.DateTimeField(auto_now_add=True)
    observacao = models.TextField(blank=True)

    class Meta:
        ordering = ["-alterado_em"]

    def __str__(self):
        return f"{self.preco_cliente_id}: {self.preco_anterior} -> {self.preco_novo}"


class Venda(TimeStampedModel):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="vendas")
    condicao_pagamento = models.ForeignKey(
        CondicaoPagamento,
        on_delete=models.PROTECT,
        related_name="vendas",
    )
    data_venda = models.DateField(default=timezone.localdate)
    valor_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        ordering = ["-data_venda", "-id"]

    def __str__(self):
        return f"Venda #{self.pk} - {self.cliente}"


class ItemVenda(TimeStampedModel):
    venda = models.ForeignKey(Venda, on_delete=models.CASCADE, related_name="itens")
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name="itens_venda")
    quantidade = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    preco_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        ordering = ["venda_id", "id"]

    def __str__(self):
        return f"{self.produto} x {self.quantidade}"


class NotificacaoPreco(models.Model):
    class Status(models.TextChoices):
        PENDENTE = "PENDENTE", "Pendente"
        ENVIADA = "ENVIADA", "Enviada"
        ERRO = "ERRO", "Erro"

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="notificacoes")
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name="notificacoes")
    item_venda = models.ForeignKey(
        ItemVenda,
        on_delete=models.SET_NULL,
        related_name="notificacoes",
        blank=True,
        null=True,
    )
    preco_pago = models.DecimalField(max_digits=10, decimal_places=2)
    preco_atual = models.DecimalField(max_digits=10, decimal_places=2)
    mensagem = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDENTE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["item_venda", "preco_atual"],
                name="unique_notificacao_item_preco_atual",
            )
        ]

    def __str__(self):
        return f"{self.cliente} - {self.produto} - {self.status}"
