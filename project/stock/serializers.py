from rest_framework import serializers
from .models import StockCategory, StockItem, StockMovement


class StockCategorySerializer(serializers.ModelSerializer):
    """Serializer for StockCategory model"""
    stock_items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = StockCategory
        fields = ['id', 'name', 'description', 'created_at', 'stock_items_count']
        read_only_fields = ['id', 'created_at']
    
    def get_stock_items_count(self, obj):
        """Get count of stock items in this category"""
        return obj.stock_items.count()
    
    def create(self, validated_data):
        """Create category with current user as owner"""
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)


class StockItemSerializer(serializers.ModelSerializer):
    """Serializer for StockItem model"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    stock_status = serializers.CharField(read_only=True)
    total_value = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    is_out_of_stock = serializers.BooleanField(read_only=True)
    is_overstocked = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = StockItem
        fields = [
            'id', 'name', 'sku', 'description', 'category', 'category_name',
            'quantity', 'price_per_unit', 'location', 'minimum_stock_level',
            'maximum_stock_level', 'priority', 'date_added', 'last_updated',
            'stock_status', 'total_value', 'is_low_stock', 'is_out_of_stock', 'is_overstocked'
        ]
        read_only_fields = ['id', 'date_added', 'last_updated']
    
    def validate(self, attrs):
        """Custom validation for stock item"""
        if 'maximum_stock_level' in attrs and 'minimum_stock_level' in attrs:
            if attrs['maximum_stock_level'] <= attrs['minimum_stock_level']:
                raise serializers.ValidationError(
                    'Maximum stock level must be greater than minimum stock level'
                )
        return attrs
    
    def create(self, validated_data):
        """Create stock item with current user as owner"""
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)


class StockMovementSerializer(serializers.ModelSerializer):
    """Serializer for StockMovement model"""
    stock_item_name = serializers.CharField(source='stock_item.name', read_only=True)
    stock_item_sku = serializers.CharField(source='stock_item.sku', read_only=True)
    changed_by_email = serializers.CharField(source='changed_by.email', read_only=True)
    
    class Meta:
        model = StockMovement
        fields = [
            'id', 'stock_item', 'stock_item_name', 'stock_item_sku',
            'movement_type', 'quantity_changed', 'previous_quantity',
            'new_quantity', 'reason', 'notes', 'changed_by_email', 'timestamp'
        ]
        read_only_fields = ['id', 'previous_quantity', 'new_quantity', 'timestamp']
    
    def create(self, validated_data):
        """Create movement with current user as changed_by"""
        validated_data['changed_by'] = self.context['request'].user
        return super().create(validated_data)


class StockAdjustmentSerializer(serializers.Serializer):
    """Serializer for stock quantity adjustments"""
    adjustment_type = serializers.ChoiceField(choices=[
        ('set', 'Set to specific quantity'),
        ('add', 'Add quantity'),
        ('subtract', 'Subtract quantity')
    ])
    quantity = serializers.IntegerField(min_value=0)
    reason = serializers.CharField(max_length=200, required=False)
    notes = serializers.CharField(required=False)
    
    def validate(self, attrs):
        """Validate adjustment parameters"""
        if attrs['adjustment_type'] == 'subtract':
            stock_item = self.context['stock_item']
            if attrs['quantity'] > stock_item.quantity:
                raise serializers.ValidationError(
                    f"Cannot subtract {attrs['quantity']} items. Only {stock_item.quantity} available."
                )
        return attrs


class StockSummarySerializer(serializers.Serializer):
    """Serializer for stock summary data"""
    total_items = serializers.IntegerField()
    total_categories = serializers.IntegerField()
    low_stock_items = serializers.IntegerField()
    out_of_stock_items = serializers.IntegerField()
    overstocked_items = serializers.IntegerField()
    total_stock_value = serializers.DecimalField(max_digits=15, decimal_places=2)
    recent_movements = StockMovementSerializer(many=True)