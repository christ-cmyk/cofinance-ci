from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from apps.credits.models import LoanApplication
from apps.repayments.models import Payment
from apps.insurance.models import Subscription
from .models import Notification


@receiver(pre_save, sender=LoanApplication)
def store_old_status(sender, instance, **kwargs):
    if instance.pk:
        try:
            old = sender.objects.get(pk=instance.pk)
            instance._old_status = old.status
        except sender.DoesNotExist:
            instance._old_status = None
    else:
        instance._old_status = None


@receiver(post_save, sender=LoanApplication)
def loan_status_changed(sender, instance, created, **kwargs):
    if not created and instance._old_status != instance.status:
        Notification.objects.create(
            recipient=instance.client,
            title="Mise à jour de votre demande de crédit",
            message=(
                f"Votre demande #{instance.pk} est maintenant "
                f"au statut : {instance.get_status_display()}."
            ),
            notif_type=Notification.NotifType.CREDIT_STATUS,
            related_object_id=instance.pk,
        )


@receiver(post_save, sender=Payment)
def payment_confirmation(sender, instance, created, **kwargs):
    if created:
        client = instance.schedule.loan.client
        Notification.objects.create(
            recipient=client,
            title="Paiement confirmé",
            message=(
                f"Paiement de {instance.amount_paid} FCFA confirmé "
                f"par {instance.payment_method}."
            ),
            notif_type=Notification.NotifType.PAYMENT,
            related_object_id=instance.pk,
        )


@receiver(post_save, sender=Subscription)
def subscription_confirmation(sender, instance, created, **kwargs):
    if created:
        Notification.objects.create(
            recipient=instance.client,
            title="Souscription confirmée",
            message=(
                f"Votre souscription à {instance.product.name} "
                f"a bien été enregistrée."
            ),
            notif_type=Notification.NotifType.INSURANCE,
            related_object_id=instance.pk,
        )
