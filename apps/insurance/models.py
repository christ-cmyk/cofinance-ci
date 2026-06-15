from django.db import models
from django.conf import settings


class InsuranceProduct(models.Model):
    class CoverageType(models.TextChoices):
        VIE = 'VIE', 'Vie'
        DECES_INVALIDITE = 'DECES_INVALIDITE', 'Décès & Invalidité'

    name = models.CharField(max_length=200, verbose_name="Nom du produit")
    description = models.TextField(verbose_name="Description")
    premium = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prime (FCFA)")
    coverage_type = models.CharField(
        max_length=20,
        choices=CoverageType.choices,
        verbose_name="Type de couverture",
    )
    duration_days = models.PositiveIntegerField(verbose_name="Durée (jours)")

    class Meta:
        verbose_name = "Produit d'assurance"
        verbose_name_plural = "Produits d'assurance"

    def __str__(self):
        return self.name


class Subscription(models.Model):
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='insurance_subscriptions',
        verbose_name="Client",
    )
    product = models.ForeignKey(
        InsuranceProduct,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name="Produit",
    )
    start_date = models.DateField(verbose_name="Date de début")
    end_date = models.DateField(verbose_name="Date de fin")
    is_active = models.BooleanField(default=True, verbose_name="Active")
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Souscription"
        verbose_name_plural = "Souscriptions"
        ordering = ['-subscribed_at']

    def __str__(self):
        return f"{self.client.username} — {self.product.name}"
