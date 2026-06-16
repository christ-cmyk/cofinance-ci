from django.urls import path, include
from django.views.generic import RedirectView
from apps.accounts.web_views import LoginWebView, RegisterWebView, LogoutWebView, ProfileWebView
from apps.credits.web_views import ClientCreditListView, ClientCreditApplyView, ClientCreditDetailView
from apps.credits.admin_views import AdminCreditListView
from apps.repayments.web_views import ClientRepaymentListView
from apps.insurance.web_views import InsuranceCatalogView, SubscribeView, MySubscriptionsView
from apps.notifications.web_views import NotificationListWebView, MarkNotificationAsReadWebView, MarkAllNotificationsAsReadWebView
from apps.dashboard.web_views import ClientDashboardView, AgentDashboardView, AdminDashboardView
from apps.chat.views import AssignAgentView

urlpatterns = [
    path('', LoginWebView.as_view(), name='home'),
    path('login/', LoginWebView.as_view(), name='login'),
    path('register/', RegisterWebView.as_view(), name='register'),
    path('logout/', LogoutWebView.as_view(), name='logout'),

    # Client
    path('client/dashboard/', ClientDashboardView.as_view(), name='client-dashboard'),
    path('client/profile/', ProfileWebView.as_view(), name='client-profile'),
    path('client/credits/', ClientCreditListView.as_view(), name='client-credit-list'),
    path('client/credits/apply/', ClientCreditApplyView.as_view(), name='client-credit-apply'),
    path('client/credits/<int:pk>/', ClientCreditDetailView.as_view(), name='client-credit-detail'),
    path('client/repayments/', ClientRepaymentListView.as_view(), name='client-repayment-list'),
    path('client/insurance/', InsuranceCatalogView.as_view(), name='insurance-catalog'),
    path('client/insurance/subscribe/', SubscribeView.as_view(), name='insurance-subscribe'),
    path('client/insurance/my/', MySubscriptionsView.as_view(), name='insurance-my'),
    path('client/insurance/my-subscriptions/', MySubscriptionsView.as_view(), name='insurance-my-subscriptions'),
    path('client/notifications/', NotificationListWebView.as_view(), name='client-notifications'),
    path('client/notifications/<int:pk>/read/', MarkNotificationAsReadWebView.as_view(), name='notification-read'),
    path('client/notifications/read-all/', MarkAllNotificationsAsReadWebView.as_view(), name='notification-read-all'),
    path('client/chat/', include('apps.chat.web_urls')),
    path('client/chat/<int:pk>/', include('apps.chat.detail_urls')),

    # Agent
    path('agent/dashboard/', AgentDashboardView.as_view(), name='agent-dashboard'),
    path('agent/loans/', include('apps.credits.agent_urls')),
    path('agent/payments/', include('apps.repayments.agent_urls')),
    path('agent/chat/', include('apps.chat.agent_urls')),

    # Admin
    path('admin-panel/dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('admin-panel/credits/', AdminCreditListView.as_view(), name='admin-credit-list'),
]
