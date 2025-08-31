from django.contrib import admin
from .models import StockCategory, StockItem, StockMovement


@admin.register(StockCategory)
class StockCategoryAdmin(admin.ModelAdmin):
    """Admin interface for StockCategory model"""
    list_display = ('name', 'owner', 'created_at', 'items_count')
    list_filter = ('created_at', 'owner')
    search_fields = ('name', 'description', 'owner__email')
    readonly_fields = ('created_at',)
    ordering = ('name',)

    def items_count(self, obj):
        """Display count of items in category"""
        return obj.stock_items.count()
    items_count.short_description = 'Items Count'

    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        return super().get_queryset(request).select_related('owner')


@admin.register(StockItem)
class StockItemAdmin(admin.ModelAdmin):
    """Admin interface for StockItem model"""
    list_display = (
        'name', 'sku', 'category', 'quantity', 'price_per_unit',
        'display_stock_status', 'priority', 'owner', 'last_updated'
    )
    list_filter = ('priority', 'category', 'owner', 'date_added', 'last_updated')
    search_fields = ('name', 'sku', 'description', 'location', 'owner__email')
    readonly_fields = ('date_added', 'last_updated', 'display_stock_status', 'display_total_value')
    ordering = ('-last_updated',)

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'sku', 'description', 'category', 'owner')
        }),
        ('Stock Details', {
            'fields': ('quantity', 'price_per_unit', 'location', 'priority')
        }),
        ('Stock Levels', {
            'fields': ('minimum_stock_level', 'maximum_stock_level')
        }),
        ('Computed Fields', {
            'fields': ('display_stock_status', 'display_total_value'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('date_added', 'last_updated'),
            'classes': ('collapse',)
        }),
    )

    @admin.display(description='Stock Status')
    def display_stock_status(self, obj):
        """Display stock status with color coding"""
        status = getattr(obj, 'stock_status', 'normal')
        colors = {
            'out_of_stock': 'red',
            'low_stock': 'orange',
            'overstocked': 'blue',
            'normal': 'green'
        }
        return f'<span style="color: {colors.get(status, "black")}">{status.replace("_", " ").title()}</span>'
    display_stock_status.allow_tags = True

    @admin.display(description='Total Value')
    def display_total_value(self, obj):
        """Safe total value calculation"""
        quantity = getattr(obj, 'quantity', 0) or 0
        price = getattr(obj, 'price_per_unit', 0) or 0
        return quantity * price

    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        return super().get_queryset(request).select_related('category', 'owner')


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    """Admin interface for StockMovement model"""
    list_display = (
        'stock_item', 'movement_type', 'quantity_changed',
        'previous_quantity', 'new_quantity', 'changed_by', 'timestamp'
    )
    list_filter = ('movement_type', 'timestamp', 'changed_by')
    search_fields = (
        'stock_item__name', 'stock_item__sku', 'reason',
        'notes', 'changed_by__email'
    )
    readonly_fields = (
        'stock_item', 'movement_type', 'quantity_changed',
        'previous_quantity', 'new_quantity', 'reason',
        'notes', 'changed_by', 'timestamp'
    )
    ordering = ('-timestamp',)

    fieldsets = (
        ('Movement Information', {
            'fields': ('stock_item', 'movement_type', 'changed_by', 'timestamp')
        }),
        ('Quantity Changes', {
            'fields': ('quantity_changed', 'previous_quantity', 'new_quantity')
        }),
        ('Additional Details', {
            'fields': ('reason', 'notes'),
            'classes': ('collapse',)
        }),
    )

    # Disable adding/editing/deleting movements through admin
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        return super().get_queryset(request).select_related(
            'stock_item', 'stock_item__category', 'changed_by'
        )
