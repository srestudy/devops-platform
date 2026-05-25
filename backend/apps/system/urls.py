from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LoginView, UserViewSet, RoleViewSet, PermissionViewSet, DeptViewSet, IPWhitelistViewSet, OperationLogViewSet

router = DefaultRouter()
router.register('users', UserViewSet, basename='user')
router.register('roles', RoleViewSet, basename='role')
router.register('permissions', PermissionViewSet, basename='permission')
router.register('depts', DeptViewSet, basename='dept')
router.register('ip-whitelist', IPWhitelistViewSet, basename='ip-whitelist')
router.register('logs', OperationLogViewSet, basename='log')

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('', include(router.urls)),
]
