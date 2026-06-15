from django.db import models
from django.conf import settings


class LoanApplication(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = 'SUBMITTED', 'Soumise'
        ANALYZING = 'ANALYZING', 'En analyse'
        APPROVED = 'APPROVED', 'Approuvée'
        DISBURSED = 'DISBURSED', 'Décaissée'
        REJECTED = 'REJECTED', 'Rejetée'

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='loan_applications',
        verbose_name="Client",
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='managed_loans',
        verbose_name="Agent",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Montant demandé",
    )
    purpose = models.TextField(verbose_name="Objet du crédit")
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.SUBMITTED,
        verbose_name="Statut",
    )
    eligibility_score = models.IntegerField(
        blank=True, null=True,
        verbose_name="Score d'éligibilité",
    )
    documents = models.FileField(
        upload_to='documents/',
        blank=True, null=True,
        verbose_name="Pièces justificatives",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Demande de crédit"
        verbose_name_plural = "Demandes de crédit"
        ordering = ['-submitted_at']

    def __str__(self):
        return f"Demande #{self.pk} — {self.client.username} ({self.amount} FCFA)"


class RepaymentSchedule(models.Model):
    loan = models.ForeignKey(
        LoanApplication,
        on_delete=models.CASCADE,
        related_name='repayment_schedules',
        verbose_name="Crédit",
    )
    installment_number = models.PositiveIntegerField(verbose_name="Numéro d'échéance")
    due_date = models.DateField(verbose_name="Date d'échéance")
    amount_due = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Montant dû",
    )
    is_paid = models.BooleanField(default=False, verbose_name="Payée")

    class Meta:
        verbose_name = "Échéance de remboursement"
        verbose_name_plural = "Échéances de remboursement"
        ordering = ['loan', 'installment_number']
        unique_together = ['loan', 'installment_number']

    def __str__(self):
        return f"Échéance #{self.installment_number} — {self.loan} ({self.due_date})"
