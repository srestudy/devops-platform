from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TemplateViewSet, ScriptViewSet

router = DefaultRouter()
router.register('templates', TemplateViewSet, basename='template')
router.register('scripts', ScriptViewSet, basename='script')

urlpatterns = [
    path('', include(router.urls)),
]
