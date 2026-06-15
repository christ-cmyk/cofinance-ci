from django.urls import path
from .views import (
    ConversationCreateView,
    ConversationListView,
    ConversationDetailView,
    AssignAgentView,
    CloseConversationView,
)

urlpatterns = [
    path('conversations/', ConversationListView.as_view(), name='chat-conversations'),
    path('conversations/create/', ConversationCreateView.as_view(), name='chat-create'),
    path('conversations/<int:pk>/', ConversationDetailView.as_view(), name='chat-detail'),
    path('conversations/<int:pk>/assign/', AssignAgentView.as_view(), name='chat-assign'),
    path('conversations/<int:pk>/close/', CloseConversationView.as_view(), name='chat-close'),
]
