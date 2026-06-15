from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiResponse

from .models import Notification
from .serializers import NotificationSerializer


@extend_schema_view(
    get=extend_schema(
        summary="Mes notifications",
        description="Retourne la liste des notifications de l'utilisateur connecté.",
        tags=["Notifications"],
    ),
)
class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


@extend_schema_view(
    patch=extend_schema(
        summary="Marquer une notification comme lue",
        description="Marque une notification spécifique comme lue.",
        tags=["Notifications"],
    ),
)
class MarkAsReadView(generics.UpdateAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    def update(self, request, *args, **kwargs):
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=['is_read'])
        return Response(self.get_serializer(notification).data)


@extend_schema_view(
    patch=extend_schema(
        summary="Tout marquer comme lu",
        description="Marque toutes les notifications de l'utilisateur comme lues.",
        responses={200: OpenApiResponse(description='Toutes les notifications marquées comme lues')},
        tags=['Notifications'],
    ),
)
class MarkAllAsReadView(generics.GenericAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def patch(self, request, *args, **kwargs):
        count = Notification.objects.filter(
            recipient=request.user, is_read=False,
        ).update(is_read=True)
        return Response({'marked_read': count})
