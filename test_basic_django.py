#!/usr/bin/env python
"""
Basic Django test to check if the application is working
"""
import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio.settings')

# Setup Django
django.setup()

from django.conf import settings
from django.core.management import execute_from_command_line

def test_basic_setup():
    print("🔧 Basic Django Configuration Test")
    print("=" * 45)
    
    print(f"✅ Django Version: {django.get_version()}")
    print(f"✅ DEBUG: {settings.DEBUG}")
    print(f"✅ ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
    print(f"✅ SECRET_KEY: {'Set' if settings.SECRET_KEY else 'Missing'}")
    print()
    
    # Test database connection
    print("🗄️  Testing Database Connection:")
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            print("   ✅ Database connection successful")
    except Exception as e:
        print(f"   ❌ Database connection failed: {e}")
    print()
    
    # Test URL configuration
    print("🌐 Testing URL Configuration:")
    try:
        from django.urls import reverse
        home_url = reverse('index')
        print(f"   ✅ Home URL resolved: {home_url}")
    except Exception as e:
        print(f"   ❌ URL resolution failed: {e}")
    print()
    
    # Test static files configuration
    print("📁 Static Files Configuration:")
    print(f"   STATIC_URL: {settings.STATIC_URL}")
    print(f"   STATIC_ROOT: {settings.STATIC_ROOT}")
    print(f"   STATICFILES_DIRS: {settings.STATICFILES_DIRS}")
    print()
    
    # Check if we can import views
    print("📄 Testing Views Import:")
    try:
        from main.views import index
        print("   ✅ Views imported successfully")
    except Exception as e:
        print(f"   ❌ Views import failed: {e}")
    print()
    
    print("🚀 Recommendations:")
    if settings.DEBUG:
        print("   ⚠️  DEBUG is True - should be False for production")
    else:
        print("   ✅ DEBUG is False (production ready)")
    
    if '*' in settings.ALLOWED_HOSTS:
        print("   ⚠️  ALLOWED_HOSTS includes '*' - this is for testing only")
    else:
        print("   ✅ ALLOWED_HOSTS properly configured")

if __name__ == '__main__':
    test_basic_setup()
