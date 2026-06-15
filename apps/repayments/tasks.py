from datetime import date, timedelta
from celery import shared_task
from apps.credits.models import RepaymentSchedule
from apps.notifications.models import Notification


@shared_task
def send_due_date_alert():
    reminder_date = date.today() + timedelta(days=3)
    schedules = RepaymentSchedule.objects.filter(
        due_date=reminder_date,
        is_paid=False,
    ).select_related('loan__client')
    for schedule in schedules:
        Notification.objects.create(
            recipient=schedule.loan.client,
            title="Rappel d'échéance",
            message=(
                f"Rappel : votre échéance #{schedule.installment_number} "
                f"de {schedule.amount_due} FCFA arrive à échéance le "
                f"{schedule.due_date:%d/%m/%Y}."
            ),
            notif_type=Notification.NotifType.PAYMENT,
            related_object_id=schedule.pk,
        )
    return f"{schedules.count()} alertes d'échéance envoyées"


@shared_task
def send_overdue_alert():
    overdue_date = date.today() - timedelta(days=1)
    schedules = RepaymentSchedule.objects.filter(
        due_date=overdue_date,
        is_paid=False,
    ).select_related('loan__client')
    count = 0
    for schedule in schedules:
        from .services import calculate_penalty
        penalty = calculate_penalty(schedule)
        Notification.objects.create(
            recipient=schedule.loan.client,
            title="Retard de paiement",
            message=(
                f"Retard de paiement : échéance #{schedule.installment_number} "
                f"de {schedule.amount_due} FCFA due le {schedule.due_date:%d/%m/%Y}. "
                f"Pénalité appliquée : {penalty} FCFA."
            ),
            notif_type=Notification.NotifType.PAYMENT,
            related_object_id=schedule.pk,
        )
        count += 1
    return f"{count} alertes de retard envoyées"
