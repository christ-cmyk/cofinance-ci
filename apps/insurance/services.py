from datetime import date, timedelta
from celery import shared_task
from .models import Subscription
from apps.notifications.models import Notification


@shared_task
def check_expiring_subscriptions():
    alert_date = date.today() + timedelta(days=15)
    subscriptions = Subscription.objects.filter(
        end_date=alert_date,
        is_active=True,
    ).select_related('client', 'product')
    for sub in subscriptions:
        Notification.objects.create(
            recipient=sub.client,
            title="Expiration d'assurance",
            message=(
                f"Votre assurance {sub.product.name} expire le "
                f"{sub.end_date:%d/%m/%Y}. Pensez à la renouveler."
            ),
            notif_type='INSURANCE',
            related_object_id=sub.pk,
        )
    return f"{subscriptions.count()} alertes d'expiration envoyées"
