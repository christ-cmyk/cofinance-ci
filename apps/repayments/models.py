from django.db import models
from django.conf import settings
from apps.credits.models import RepaymentSchedule


class Payment(models.Model):
    class PaymentMethod(models.TextChoices):
        ORANGE_MONEY = 'OrangeMoney', 'Orange Money'
        WAVE = 'Wave', 'Wave'
        MTN = 'MTN', 'MTN Mobile Money'
        CASH = 'Cash', 'Espèces'

    schedule = models.ForeignKey(
        RepaymentSchedule,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name="Échéance",
    )
    paid_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de paiement")
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Montant payé",
    )
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='recorded_payments',
        verbose_name="Enregistré par",
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        verbose_name="Moyen de paiement",
    )
    penalty = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Pénalité",
    )

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ['-paid_at']

    def __str__(self):
        return f"Paiement #{self.pk} — {self.amount_paid} FCFA ({self.payment_method})"
