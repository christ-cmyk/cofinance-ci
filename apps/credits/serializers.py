from rest_framework import serializers
from .models import LoanApplication, RepaymentSchedule


class RepaymentScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = RepaymentSchedule
        fields = ['id', 'installment_number', 'due_date', 'amount_due', 'is_paid']


class LoanApplicationSerializer(serializers.ModelSerializer):
    schedules = RepaymentScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = LoanApplication
        fields = [
            'id', 'client', 'agent', 'amount', 'purpose', 'status',
            'eligibility_score', 'documents', 'submitted_at', 'updated_at',
            'schedules',
        ]
        read_only_fields = [
            'id', 'client', 'agent', 'status', 'eligibility_score',
            'submitted_at', 'updated_at', 'schedules',
        ]


class LoanApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanApplication
        fields = ['amount', 'purpose', 'documents']

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        loan = LoanApplication.objects.create(**validated_data)
        from .services import calculate_eligibility_score
        loan.eligibility_score = calculate_eligibility_score(loan)
        loan.save(update_fields=['eligibility_score'])
        return loan


class LoanApplicationStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=LoanApplication.Status.choices)
