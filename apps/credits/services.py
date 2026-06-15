from datetime import date, timedelta
from decimal import Decimal
from .models import LoanApplication, RepaymentSchedule


def calculate_eligibility_score(loan: LoanApplication) -> int:
    score = 50
    if loan.amount < 100000:
        score += 20
    elif loan.amount < 500000:
        score += 10
    if loan.client.loan_applications.filter(status=LoanApplication.Status.DISBURSED).exists():
        score += 15
    if loan.client.loan_applications.filter(
        status=LoanApplication.Status.REJECTED
    ).count() > 2:
        score -= 20
    return max(0, min(score, 100))


def generate_repayment_schedule(loan: LoanApplication, nb_installments: int, rate: Decimal) -> list[RepaymentSchedule]:
    total_interest = loan.amount * rate / Decimal('100')
    total = loan.amount + total_interest
    installment_amount = total / Decimal(str(nb_installments))
    installment_amount = installment_amount.quantize(Decimal('0.01'))

    schedules = []
    start_date = date.today() + timedelta(days=30)
    for i in range(1, nb_installments + 1):
        due = start_date + timedelta(days=30 * (i - 1))
        schedule = RepaymentSchedule.objects.create(
            loan=loan,
            installment_number=i,
            due_date=due,
            amount_due=installment_amount,
        )
        schedules.append(schedule)
    return schedules
