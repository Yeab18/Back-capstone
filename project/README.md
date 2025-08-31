# Stock Management API

A comprehensive Django REST Framework API for managing stock inventory with user authentication and owner-based access control.

## Features

- **Custom User Authentication**: Email-based authentication with token support
- **Stock Categories**: Organize items into categories
- **Stock Items**: Complete inventory management with SKU, pricing, and location tracking
- **Stock Movements**: Audit trail for all stock changes
- **Owner-based Access**: Users only see their own data
- **Advanced Filtering**: Search, filter, and order all resources
- **Admin Interface**: Complete admin panel with optimized queries
- **RESTful API**: Clean, consistent API design

## Models

### CustomUser
- Email-based authentication
- Standard Django user fields

### StockCategory
- name, description, owner, created_at
- Unique name per owner

### StockItem
- Complete product information (name, SKU, description)
- Inventory tracking (quantity, location, stock levels)
- Pricing and priority management
- Owner-based access control

### StockMovement
- Audit trail for all stock changes
- Multiple movement types (received, sold, damaged, returned, adjustment)
- Automatic quantity calculations

## API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/profile/` - User profile

### Stock Management
- `GET/POST /api/categories/` - List/Create categories
- `GET/PUT/PATCH/DELETE /api/categories/{id}/` - Category details
- `GET/POST /api/stockitems/` - List/Create stock items
- `GET/PUT/PATCH/DELETE /api/stockitems/{id}/` - Stock item details
- `GET /api/stockitems/low_stock/` - Items with low stock
- `GET /api/stockitems/out_of_stock/` - Out of stock items
- `GET /api/stockitems/overstocked/` - Overstocked items
- `POST /api/stockitems/{id}/adjust_quantity/` - Adjust stock quantity
- `GET /api/stockitems/summary/` - Stock summary statistics
- `GET /api/stockmovements/` - List stock movements (read-only)

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Create Superuser**:
   ```bash
   python create_superuser.py
   ```
   Default superuser: admin@example.com / admin123

4. **Load Sample Data**:
   ```bash
   python load_sample_data.py
   ```
   Demo user: demo@example.com / demo123

5. **Start Development Server**:
   ```bash
   python manage.py runserver
   ```

6. **Test API**:
   ```bash
   python test_api.py
   ```

## Usage Examples

### Authentication
```bash
# Register a new user
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "username": "user", "password": "pass123", "password_confirm": "pass123"}'

# Login
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "pass123"}'
```

### Stock Operations
```bash
# Create a category (use token from login)
curl -X POST http://127.0.0.1:8000/api/categories/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Electronics", "description": "Electronic items"}'

# Create a stock item
curl -X POST http://127.0.0.1:8000/api/stockitems/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "sku": "LAP-001",
    "category": 1,
    "quantity": 10,
    "price_per_unit": "999.99",
    "minimum_stock_level": 5,
    "maximum_stock_level": 20
  }'

# Adjust stock quantity
curl -X POST http://127.0.0.1:8000/api/stockitems/1/adjust_quantity/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "adjustment_type": "add",
    "quantity": 5,
    "reason": "New shipment received"
  }'
```

## Admin Interface

Access the admin interface at `http://127.0.0.1:8000/admin/`

Features:
- User management with custom user model
- Stock category management with item counts
- Stock item management with status indicators
- Stock movement audit trail (read-only)
- Advanced search and filtering
- Optimized queries for performance

## Security Features

- Owner-based access control
- Token authentication
- Input validation and sanitization
- Database constraints
- CORS configuration
- XSS and CSRF protection

## Performance Optimizations

- `select_related` queries to reduce database hits
- Efficient filtering and pagination
- Indexed database fields
- Optimized admin interface queries

## Production Considerations

1. Change `SECRET_KEY` in settings
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS`
4. Use environment variables for sensitive settings
5. Use a production database (PostgreSQL recommended)
6. Configure static file serving
7. Set up proper logging
8. Use HTTPS in production