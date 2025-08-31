#!/usr/bin/env python
"""
Script to test the API endpoints
"""
import os
import django
import requests
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stock_management.settings')
django.setup()

def test_api():
    """Test API endpoints"""
    base_url = 'http://127.0.0.1:8000/api'
    
    # Test user registration
    print("Testing user registration...")
    register_data = {
        'email': 'test@example.com',
        'username': 'testuser',
        'first_name': 'Test',
        'last_name': 'User',
        'password': 'testpass123',
        'password_confirm': 'testpass123'
    }
    
    try:
        response = requests.post(f'{base_url}/auth/register/', json=register_data)
        print(f"Registration: {response.status_code}")
        if response.status_code == 201:
            data = response.json()
            token = data['token']
            print(f"Token: {token}")
            
            # Test authenticated endpoints
            headers = {'Authorization': f'Token {token}'}
            
            # Test categories
            print("\nTesting categories...")
            cat_response = requests.get(f'{base_url}/categories/', headers=headers)
            print(f"Categories: {cat_response.status_code}")
            
            # Test stock items
            print("\nTesting stock items...")
            items_response = requests.get(f'{base_url}/stockitems/', headers=headers)
            print(f"Stock items: {items_response.status_code}")
            
            # Test summary
            print("\nTesting summary...")
            summary_response = requests.get(f'{base_url}/stockitems/summary/', headers=headers)
            print(f"Summary: {summary_response.status_code}")
            
            print("\nAPI testing completed!")
        
    except requests.exceptions.ConnectionError:
        print("Server not running. Start with: python manage.py runserver")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    test_api()