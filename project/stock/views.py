from django.db.models import Q, Sum, Count
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import StockCategory, StockItem, StockMovement
from .serializers import (
    StockCategorySerializer, StockItemSerializer, StockMovementSerializer,
    StockAdjustmentSerializer, StockSummarySerializer
)
from .permissions import IsOwner, IsMovementOwner


class StockCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for StockCategory model"""
    serializer_class = StockCategorySerializer
    permission_classes = [IsAuthenticated, IsOwner]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    
    def get_queryset(self):
        """Filter categories by owner"""
        return StockCategory.objects.filter(owner=self.request.user).select_related('owner')


class StockItemViewSet(viewsets.ModelViewSet):
    """ViewSet for StockItem model"""
    serializer_class = StockItemSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    search_fields = ['name', 'sku', 'description', 'location']
    ordering_fields = ['name', 'sku', 'quantity', 'price_per_unit', 'date_added', 'last_updated']
    ordering = ['-last_updated']
    filterset_fields = ['category', 'priority']
    
    def get_queryset(self):
        """Filter stock items by owner"""
        return StockItem.objects.filter(
            owner=self.request.user
        ).select_related('category', 'owner')
    
    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """Get items with low stock"""
        low_stock_items = self.get_queryset().filter(
            quantity__lte=models.F('minimum_stock_level')
        )
        serializer = self.get_serializer(low_stock_items, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def out_of_stock(self, request):
        """Get items that are out of stock"""
        out_of_stock_items = self.get_queryset().filter(quantity=0)
        serializer = self.get_serializer(out_of_stock_items, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def overstocked(self, request):
        """Get items that are overstocked"""
        overstocked_items = self.get_queryset().filter(
            quantity__gte=models.F('maximum_stock_level')
        )
        serializer = self.get_serializer(overstocked_items, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def adjust_quantity(self, request, pk=None):
        """Adjust stock quantity for an item"""
        stock_item = self.get_object()
        serializer = StockAdjustmentSerializer(
            data=request.data,
            context={'stock_item': stock_item}
        )
        
        if serializer.is_valid():
            adjustment_type = serializer.validated_data['adjustment_type']
            quantity = serializer.validated_data['quantity']
            reason = serializer.validated_data.get('reason', 'Manual adjustment')
            notes = serializer.validated_data.get('notes', '')
            
            previous_quantity = stock_item.quantity
            
            if adjustment_type == 'set':
                new_quantity = quantity
                quantity_changed = quantity - previous_quantity
            elif adjustment_type == 'add':
                new_quantity = previous_quantity + quantity
                quantity_changed = quantity
            else:  # subtract
                new_quantity = max(0, previous_quantity - quantity)
                quantity_changed = -quantity
            
            # Create stock movement record
            StockMovement.objects.create(
                stock_item=stock_item,
                movement_type='adjustment',
                quantity_changed=quantity_changed,
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                reason=reason,
                notes=notes,
                changed_by=request.user
            )
            
            # Update stock item quantity
            stock_item.quantity = new_quantity
            stock_item.save()
            
            return Response({
                'message': 'Stock quantity adjusted successfully',
                'previous_quantity': previous_quantity,
                'new_quantity': new_quantity,
                'quantity_changed': quantity_changed
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get stock summary statistics"""
        queryset = self.get_queryset()
        
        # Calculate summary statistics
        total_items = queryset.count()
        total_categories = StockCategory.objects.filter(owner=request.user).count()
        low_stock_items = queryset.filter(
            quantity__lte=models.F('minimum_stock_level')
        ).count()
        out_of_stock_items = queryset.filter(quantity=0).count()
        overstocked_items = queryset.filter(
            quantity__gte=models.F('maximum_stock_level')
        ).count()
        
        # Calculate total stock value
        total_value = queryset.aggregate(
            total=Sum(models.F('quantity') * models.F('price_per_unit'))
        )['total'] or 0
        
        # Get recent movements
        recent_movements = StockMovement.objects.filter(
            stock_item__owner=request.user
        ).select_related('stock_item', 'changed_by')[:10]
        
        summary_data = {
            'total_items': total_items,
            'total_categories': total_categories,
            'low_stock_items': low_stock_items,
            'out_of_stock_items': out_of_stock_items,
            'overstocked_items': overstocked_items,
            'total_stock_value': total_value,
            'recent_movements': recent_movements
        }
        
        serializer = StockSummarySerializer(summary_data)
        return Response(serializer.data)


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for StockMovement model (read-only)"""
    serializer_class = StockMovementSerializer
    permission_classes = [IsAuthenticated, IsMovementOwner]
    search_fields = ['reason', 'notes']
    ordering_fields = ['timestamp', 'movement_type', 'quantity_changed']
    ordering = ['-timestamp']
    filterset_fields = ['movement_type', 'stock_item']
    
    def get_queryset(self):
        """Filter movements by stock item owner"""
        return StockMovement.objects.filter(
            stock_item__owner=self.request.user
        ).select_related('stock_item', 'changed_by')
    
    def get_queryset(self):
        """Filter movements with optional date filtering"""
        queryset = StockMovement.objects.filter(
            stock_item__owner=self.request.user
        ).select_related('stock_item', 'changed_by')
        
        # Optional date filtering
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        
        return queryset