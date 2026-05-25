from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import JobViewSet, BuildViewSet

router = DefaultRouter()
router.register('jobs', JobViewSet, basename='job')
router.register('builds', BuildViewSet, basename='build')

urlpatterns = [
    path('', include(router.urls)),
]
