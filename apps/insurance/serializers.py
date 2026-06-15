from rest_framework import serializers
from .models import InsuranceProduct, Subscription


class InsuranceProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = InsuranceProduct
        fields = ['id', 'name', 'description', 'premium', 'coverage_type', 'duration_days']


class SubscriptionSerializer(serializers.ModelSerializer):
    product_detail = InsuranceProductSerializer(source='product', read_only=True)

    class Meta:
        model = Subscription
        fields = [
            'id', 'client', 'product', 'product_detail',
            'start_date', 'end_date', 'is_active', 'subscribed_at',
        ]
        read_only_fields = ['id', 'client', 'is_active', 'subscribed_at', 'product_detail']


class SubscribeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = ['product', 'start_date', 'end_date']

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return Subscription.objects.create(**validated_data)
