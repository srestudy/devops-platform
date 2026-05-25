from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import JenkinsServerViewSet, JenkinsJobViewSet

router = DefaultRouter()
router.register('servers', JenkinsServerViewSet, basename='jenkins-server')
router.register('jobs', JenkinsJobViewSet, basename='jenkins-job')

urlpatterns = [
    path('', include(router.urls)),
]
