from django.urls import path
from .web_views import ClientChatDetailView

urlpatterns = [
    path('', ClientChatDetailView.as_view(), name='chat-detail'),
]
