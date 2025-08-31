from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'stockitems', views.StockItemViewSet, basename='stockitem')
router.register(r'categories', views.StockCategoryViewSet, basename='stockcategory')
router.register(r'stockmovements', views.StockMovementViewSet, basename='stockmovement')

urlpatterns = [
    path('', include(router.urls)),
]