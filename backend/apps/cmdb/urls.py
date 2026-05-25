from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BusinessLineViewSet, ProductViewSet, AppViewSet,
    EnvironmentViewSet, HostViewSet, AppHostMappingViewSet,
    AppConfigViewSet, AppDependencyViewSet
)

router = DefaultRouter()
router.register('business-lines', BusinessLineViewSet, basename='business-line')
router.register('products', ProductViewSet, basename='product')
router.register('apps', AppViewSet, basename='app')
router.register('environments', EnvironmentViewSet, basename='environment')
router.register('hosts', HostViewSet, basename='host')
router.register('app-host-mappings', AppHostMappingViewSet, basename='app-host-mapping')
router.register('app-configs', AppConfigViewSet, basename='app-config')
router.register('app-dependencies', AppDependencyViewSet, basename='app-dependency')

urlpatterns = [
    path('', include(router.urls)),
]
