from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AlertChannelViewSet, AlertRuleViewSet, AlertHistoryViewSet

router = DefaultRouter()
router.register('channels', AlertChannelViewSet, basename='alert-channel')
router.register('rules', AlertRuleViewSet, basename='alert-rule')
router.register('history', AlertHistoryViewSet, basename='alert-history')

urlpatterns = [
    path('', include(router.urls)),
]
