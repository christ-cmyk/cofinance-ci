from django.db import models
from django.conf import settings


class Notification(models.Model):
    class NotifType(models.TextChoices):
        CREDIT_STATUS = 'CREDIT_STATUS', 'Statut de crédit'
        PAYMENT = 'PAYMENT', 'Paiement'
        INSURANCE = 'INSURANCE', 'Assurance'
        CHAT = 'CHAT', 'Message'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name="Destinataire",
    )
    title = models.CharField(max_length=200, default='', verbose_name="Titre")
    message = models.TextField(verbose_name="Message")
    notif_type = models.CharField(
        max_length=20,
        choices=NotifType.choices,
        default=NotifType.CREDIT_STATUS,
        verbose_name="Type",
    )
    is_read = models.BooleanField(default=False, verbose_name="Lue")
    related_object_id = models.PositiveIntegerField(
        blank=True, null=True,
        verbose_name="ID lié",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.notif_type}] {self.recipient.username} — {self.title}"
