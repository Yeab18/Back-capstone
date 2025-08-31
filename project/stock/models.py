from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal

User = get_user_model()


class StockCategory(models.Model):
    """Model for stock categories"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stock_categories')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Stock Category'
        verbose_name_plural = 'Stock Categories'
        unique_together = ['name', 'owner']
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.owner.email})"


class StockItem(models.Model):
    """Model for stock items"""
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    category = models.ForeignKey(StockCategory, on_delete=models.CASCADE, related_name='stock_items')
    quantity = models.PositiveIntegerField(default=0)
    price_per_unit = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    location = models.CharField(max_length=100, blank=True)
    minimum_stock_level = models.PositiveIntegerField(default=0)
    maximum_stock_level = models.PositiveIntegerField(default=1000)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stock_items')
    date_added = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Stock Item'
        verbose_name_plural = 'Stock Items'
        unique_together = ['sku', 'owner']
        ordering = ['-last_updated']
    
    def __str__(self):
        return f"{self.name} (SKU: {self.sku})"
    
    def clean(self):
        """Validate that maximum stock level is greater than minimum"""
        if self.maximum_stock_level <= self.minimum_stock_level:
            raise models.ValidationError(
                'Maximum stock level must be greater than minimum stock level'
            )
    
    @property
    def is_low_stock(self):
        """Check if item is low on stock"""
        return self.quantity <= self.minimum_stock_level
    
    @property
    def is_out_of_stock(self):
        """Check if item is out of stock"""
        return self.quantity == 0
    
    @property
    def is_overstocked(self):
        """Check if item is overstocked"""
        return self.quantity >= self.maximum_stock_level
    
    @property
    def stock_status(self):
        """Get stock status"""
        if self.is_out_of_stock:
            return 'out_of_stock'
        elif self.is_low_stock:
            return 'low_stock'
        elif self.is_overstocked:
            return 'overstocked'
        return 'normal'
    
    @property
    def total_value(self):
        """Calculate total value of stock"""
        return self.quantity * self.price_per_unit


class StockMovement(models.Model):
    """Model for tracking stock movements"""
    MOVEMENT_TYPES = [
        ('received', 'Received'),
        ('sold', 'Sold'),
        ('damaged', 'Damaged'),
        ('returned', 'Returned'),
        ('adjustment', 'Adjustment'),
    ]
    
    stock_item = models.ForeignKey(StockItem, on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    quantity_changed = models.IntegerField()
    previous_quantity = models.PositiveIntegerField()
    new_quantity = models.PositiveIntegerField()
    reason = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    changed_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stock_movements')
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Stock Movement'
        verbose_name_plural = 'Stock Movements'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.stock_item.name} - {self.movement_type} ({self.quantity_changed})"
    
    def save(self, *args, **kwargs):
        """Auto-calculate quantities if not provided"""
        if not self.previous_quantity:
            self.previous_quantity = self.stock_item.quantity
        
        if not self.new_quantity:
            if self.movement_type in ['received', 'returned']:
                self.new_quantity = self.previous_quantity + abs(self.quantity_changed)
            else:  # sold, damaged, adjustment
                self.new_quantity = max(0, self.previous_quantity - abs(self.quantity_changed))
        
        super().save(*args, **kwargs)
        
        # Update the stock item quantity
        self.stock_item.quantity = self.new_quantity
        self.stock_item.save()