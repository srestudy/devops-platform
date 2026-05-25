from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CloudAccountViewSet, CloudResourceViewSet, CostBillViewSet, BudgetViewSet

router = DefaultRouter()
router.register('accounts', CloudAccountViewSet, basename='cloud-account')
router.register('resources', CloudResourceViewSet, basename='cloud-resource')
router.register('bills', CostBillViewSet, basename='cost-bill')
router.register('budgets', BudgetViewSet, basename='budget')

urlpatterns = [
    path('', include(router.urls)),
]
