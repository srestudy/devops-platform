from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SonarProjectViewSet, QualityReportViewSet

router = DefaultRouter()
router.register('sonar-projects', SonarProjectViewSet, basename='sonar-project')
router.register('reports', QualityReportViewSet, basename='quality-report')

urlpatterns = [
    path('', include(router.urls)),
]
