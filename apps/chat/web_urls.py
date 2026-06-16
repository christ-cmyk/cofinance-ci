from django.urls import path
from .web_views import ClientChatRoomView

urlpatterns = [
    path('', ClientChatRoomView.as_view(), name='chat-room'),
]
