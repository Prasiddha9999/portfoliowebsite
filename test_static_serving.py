#!/usr/bin/env python
"""
Test script to check if static files are being served correctly
"""
import os
import sys
import django
from django.test import Client
from django.urls import reverse

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio.settings')

# Setup Django
django.setup()

from django.conf import settings

def test_static_serving():
    print("🧪 Testing Static File Serving")
    print("=" * 40)
    
    client = Client()
    
    # Test static file URLs
    static_files = [
        '/static/css/style.css',
        '/static/js/main.js',
        '/static/img/logo.png'
    ]
    
    for url in static_files:
        print(f"Testing: {url}")
        try:
            response = client.get(url)
            print(f"   Status: {response.status_code}")
            print(f"   Content-Type: {response.get('Content-Type', 'Not set')}")
            
            if response.status_code == 200:
                print(f"   ✅ SUCCESS - File served correctly")
            elif response.status_code == 404:
                print(f"   ❌ NOT FOUND - File missing or not served")
            else:
                print(f"   ⚠️  UNEXPECTED STATUS")
                
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
        print()
    
    # Test main page
    print("Testing main page:")
    try:
        response = client.get('/')
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            content = response.content.decode('utf-8')
            if 'static/css/style.css' in content:
                print("   ✅ CSS link found in HTML")
            else:
                print("   ❌ CSS link not found in HTML")
                
            if 'static/js/main.js' in content:
                print("   ✅ JS link found in HTML")
            else:
                print("   ❌ JS link not found in HTML")
        else:
            print(f"   ❌ Main page not loading: {response.status_code}")
    except Exception as e:
        print(f"   ❌ ERROR testing main page: {e}")

if __name__ == '__main__':
    test_static_serving()
