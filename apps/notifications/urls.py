from django.urls import path
from .views import NotificationListView, MarkAsReadView, MarkAllAsReadView

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification-list'),
    path('<int:pk>/read/', MarkAsReadView.as_view(), name='notification-read'),
    path('read-all/', MarkAllAsReadView.as_view(), name='notification-read-all'),
]
