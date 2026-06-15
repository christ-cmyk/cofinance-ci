from datetime import date, timedelta
from decimal import Decimal
from apps.credits.models import RepaymentSchedule


def calculate_penalty(schedule: RepaymentSchedule) -> Decimal:
    if schedule.is_paid:
        return Decimal('0.00')
    today = date.today()
    days_overdue = (today - schedule.due_date).days
    if days_overdue <= 0:
        return Decimal('0.00')
    penalty_rate = Decimal('0.02')
    penalty = schedule.amount_due * penalty_rate * Decimal(str(days_overdue))
    return penalty.quantize(Decimal('0.01'))


def get_recovery_rate(period_days: int = 30) -> Decimal:
    cutoff = date.today() - timedelta(days=period_days)
    total = RepaymentSchedule.objects.filter(
        due_date__gte=cutoff,
    ).count()
    paid = RepaymentSchedule.objects.filter(
        due_date__gte=cutoff,
        is_paid=True,
    ).count()
    if total == 0:
        return Decimal('0.00')
    rate = (Decimal(str(paid)) / Decimal(str(total))) * Decimal('100')
    return rate.quantize(Decimal('0.01'))
