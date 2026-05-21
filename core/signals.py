from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from core.models import PrecoCliente
from core.tasks import verificar_preco_menor_para_cliente


@receiver(post_save, sender=PrecoCliente)
def disparar_verificacao_preco_cliente(sender, instance, **kwargs):
    transaction.on_commit(
        lambda: verificar_preco_menor_para_cliente.delay(instance.id)
    )
