from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='docs'),
    path('api/auth/', include('apps.accounts.urls')),
    path('api/users/', include('apps.accounts.admin_urls')),
    path('api/credits/', include('apps.credits.urls')),
    path('api/repayments/', include('apps.repayments.urls')),
    path('api/insurance/', include('apps.insurance.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/chat/', include('apps.chat.urls')),
    path('chat/', TemplateView.as_view(template_name='chat/room.html'), name='chat-room'),
    path('api/dashboard/', include('apps.dashboard.urls')),
]

from django.contrib.staticfiles.urls import staticfiles_urlpatterns
urlpatterns += staticfiles_urlpatterns()
