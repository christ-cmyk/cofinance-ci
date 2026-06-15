from django.urls import path
from .views import InsuranceProductListView, SubscribeView, MySubscriptionsView

urlpatterns = [
    path('products/', InsuranceProductListView.as_view(), name='insurance-products'),
    path('subscribe/', SubscribeView.as_view(), name='insurance-subscribe'),
    path('my-subscriptions/', MySubscriptionsView.as_view(), name='insurance-my-subscriptions'),
]
