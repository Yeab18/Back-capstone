#!/usr/bin/env python
import os
import django
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stock_management.settings')
django.setup()

from django.contrib.auth import get_user_model
from stock.models import StockCategory, StockItem, StockMovement

User = get_user_model()

def create_sample_data():
    """Create sample data for testing"""
    
    # Get or create a demo user
    demo_user, created = User.objects.get_or_create(
        email='demo@example.com',
        defaults={
            'username': 'demo',
            'first_name': 'Demo',
            'last_name': 'User',
        }
    )
    if created:
        demo_user.set_password('demo123')
        demo_user.save()
        print('Demo user created: demo@example.com / demo123')
    
    # Create categories
    electronics = StockCategory.objects.get_or_create(
        name='Electronics',
        owner=demo_user,
        defaults={'description': 'Electronic devices and components'}
    )[0]
    
    office_supplies = StockCategory.objects.get_or_create(
        name='Office Supplies',
        owner=demo_user,
        defaults={'description': 'Office equipment and supplies'}
    )[0]
    
    # Create stock items
    items_data = [
        {
            'name': 'Laptop - Dell XPS 13',
            'sku': 'DELL-XPS-13',
            'description': 'High-performance ultrabook',
            'category': electronics,
            'quantity': 15,
            'price_per_unit': Decimal('999.99'),
            'location': 'Warehouse A - Shelf 1',
            'minimum_stock_level': 5,
            'maximum_stock_level': 25,
            'priority': 'high'
        },
        {
            'name': 'Wireless Mouse',
            'sku': 'MOUSE-WL-001',
            'description': 'Ergonomic wireless mouse',
            'category': electronics,
            'quantity': 2,
            'price_per_unit': Decimal('29.99'),
            'location': 'Warehouse A - Shelf 2',
            'minimum_stock_level': 10,
            'maximum_stock_level': 50,
            'priority': 'medium'
        },
        {
            'name': 'Office Chair',
            'sku': 'CHAIR-ERG-001',
            'description': 'Ergonomic office chair',
            'category': office_supplies,
            'quantity': 8,
            'price_per_unit': Decimal('199.99'),
            'location': 'Warehouse B - Section 1',
            'minimum_stock_level': 3,
            'maximum_stock_level': 15,
            'priority': 'medium'
        }
    ]
    
    for item_data in items_data:
        item, created = StockItem.objects.get_or_create(
            sku=item_data['sku'],
            owner=demo_user,
            defaults=item_data
        )
        if created:
            print(f'Created stock item: {item.name}')
    
    print('Sample data loaded successfully!')

if __name__ == '__main__':
    create_sample_data()