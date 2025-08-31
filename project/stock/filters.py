import django_filters
from .models import StockItem, StockMovement


class StockItemFilter(django_filters.FilterSet):
    """Filter for StockItem model"""
    name = django_filters.CharFilter(lookup_expr='icontains')
    sku = django_filters.CharFilter(lookup_expr='icontains')
    min_quantity = django_filters.NumberFilter(field_name='quantity', lookup_expr='gte')
    max_quantity = django_filters.NumberFilter(field_name='quantity', lookup_expr='lte')
    min_price = django_filters.NumberFilter(field_name='price_per_unit', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price_per_unit', lookup_expr='lte')
    is_low_stock = django_filters.BooleanFilter(method='filter_low_stock')
    is_out_of_stock = django_filters.BooleanFilter(method='filter_out_of_stock')
    is_overstocked = django_filters.BooleanFilter(method='filter_overstocked')
    
    class Meta:
        model = StockItem
        fields = ['category', 'priority']
    
    def filter_low_stock(self, queryset, name, value):
        if value:
            return queryset.filter(quantity__lte=models.F('minimum_stock_level'))
        return queryset
    
    def filter_out_of_stock(self, queryset, name, value):
        if value:
            return queryset.filter(quantity=0)
        return queryset
    
    def filter_overstocked(self, queryset, name, value):
        if value:
            return queryset.filter(quantity__gte=models.F('maximum_stock_level'))
        return queryset


class StockMovementFilter(django_filters.FilterSet):
    """Filter for StockMovement model"""
    start_date = django_filters.DateTimeFilter(field_name='timestamp', lookup_expr='gte')
    end_date = django_filters.DateTimeFilter(field_name='timestamp', lookup_expr='lte')
    stock_item_name = django_filters.CharFilter(
        field_name='stock_item__name', 
        lookup_expr='icontains'
    )
    
    class Meta:
        model = StockMovement
        fields = ['movement_type', 'stock_item']