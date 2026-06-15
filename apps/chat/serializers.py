from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'sender', 'content', 'sent_at', 'is_read']
        read_only_fields = ['id', 'sender', 'sent_at', 'is_read']


class ConversationListSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.username', read_only=True)
    agent_name = serializers.CharField(source='agent.username', read_only=True, default='')
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            'id', 'client', 'client_name', 'agent', 'agent_name',
            'status', 'created_at', 'updated_at', 'last_message',
        ]

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_last_message(self, obj):
        msg = obj.messages.order_by('-sent_at').first()
        if msg:
            return {'content': msg.content[:80], 'sent_at': msg.sent_at.isoformat()}
        return None


class ConversationDetailSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)
    client_name = serializers.CharField(source='client.username', read_only=True)
    agent_name = serializers.CharField(source='agent.username', read_only=True, default='')

    class Meta:
        model = Conversation
        fields = [
            'id', 'client', 'client_name', 'agent', 'agent_name',
            'status', 'created_at', 'updated_at', 'messages',
        ]


class ConversationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = []

    def create(self, validated_data):
        return Conversation.objects.create(client=self.context['request'].user)


class AssignAgentSerializer(serializers.Serializer):
    agent_id = serializers.IntegerField()
