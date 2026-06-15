from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse

from apps.accounts.permissions import IsAdmin, IsAdminOrAgent, IsClient
from .models import Conversation
from .serializers import (
    ConversationListSerializer,
    ConversationDetailSerializer,
    ConversationCreateSerializer,
    AssignAgentSerializer,
)

User = get_user_model()


@extend_schema_view(
    post=extend_schema(
        summary="Créer une conversation",
        description="Permet à un client de créer une nouvelle conversation de support.",
        tags=["Chat"],
    ),
)
class ConversationCreateView(generics.CreateAPIView):
    serializer_class = ConversationCreateSerializer
    permission_classes = [IsAuthenticated, IsClient]

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)


@extend_schema_view(
    get=extend_schema(
        summary="Liste des conversations",
        description="Client voit ses conversations, agent/admin voit toutes les conversations ouvertes.",
        tags=["Chat"],
    ),
)
class ConversationListView(generics.ListAPIView):
    serializer_class = ConversationListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'CLIENT':
            return Conversation.objects.filter(client=user)
        return Conversation.objects.all()


@extend_schema_view(
    get=extend_schema(
        summary="Détail d'une conversation avec messages",
        description="Retourne une conversation avec son historique de messages.",
        tags=["Chat"],
    ),
)
class ConversationDetailView(generics.RetrieveAPIView):
    serializer_class = ConversationDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'CLIENT':
            return Conversation.objects.filter(client=user)
        return Conversation.objects.all()


@extend_schema_view(
    patch=extend_schema(
        summary="Assigner un agent à une conversation",
        description="Permet à un admin d'assigner un agent à une conversation.",
        tags=["Chat"],
    ),
)
class AssignAgentView(generics.UpdateAPIView):
    serializer_class = AssignAgentSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def get_queryset(self):
        return Conversation.objects.all()

    def update(self, request, *args, **kwargs):
        conversation = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            agent = User.objects.get(
                pk=serializer.validated_data['agent_id'],
                role__in=['AGENT', 'ADMIN'],
            )
        except User.DoesNotExist:
            return Response({'error': 'Agent invalide'}, status=status.HTTP_400_BAD_REQUEST)
        conversation.agent = agent
        conversation.status = Conversation.Status.ASSIGNED
        conversation.save(update_fields=['agent', 'status', 'updated_at'])
        return Response(ConversationListSerializer(conversation).data)


@extend_schema_view(
    patch=extend_schema(
        summary="Fermer une conversation",
        description="Ferme une conversation. Réservé à l'agent ou l'admin assigné.",
        responses={200: OpenApiResponse(description='Conversation fermée avec succès')},
        tags=['Chat'],
    ),
)
class CloseConversationView(generics.UpdateAPIView):
    serializer_class = ConversationListSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAgent]

    def get_queryset(self):
        return Conversation.objects.filter(status__in=['OPEN', 'ASSIGNED'])

    def update(self, request, *args, **kwargs):
        conversation = self.get_object()
        conversation.status = Conversation.Status.CLOSED
        conversation.save(update_fields=['status', 'updated_at'])
        return Response(ConversationListSerializer(conversation).data)
