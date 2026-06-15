from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id', 'schedule', 'paid_at', 'amount_paid',
            'recorded_by', 'payment_method', 'penalty',
        ]
        read_only_fields = ['id', 'paid_at', 'recorded_by', 'penalty']


class PaymentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['schedule', 'amount_paid', 'payment_method']

    def create(self, validated_data):
        validated_data['recorded_by'] = self.context['request'].user
        schedule = validated_data['schedule']
        from .services import calculate_penalty
        validated_data['penalty'] = calculate_penalty(schedule)
        payment = Payment.objects.create(**validated_data)
        schedule.is_paid = True
        schedule.save(update_fields=['is_paid'])
        return payment
