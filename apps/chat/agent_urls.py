from django.urls import path
from .web_views import AgentChatRoomView

urlpatterns = [
    path('', AgentChatRoomView.as_view(), name='agent-conversations'),
]
