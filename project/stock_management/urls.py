"""
URL configuration for stock_management project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('stock.urls')),
    path('api/auth/', include('accounts.urls')),
]