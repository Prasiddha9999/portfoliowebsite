#!/usr/bin/env python
"""
Debug script to check static files configuration
Run this on your server to diagnose static files issues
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
from django.contrib.staticfiles import finders

def debug_static_files():
    print("🔍 Django Static Files Debug Information")
    print("=" * 50)
    
    print(f"📁 BASE_DIR: {settings.BASE_DIR}")
    print(f"🌐 STATIC_URL: {settings.STATIC_URL}")
    print(f"📂 STATIC_ROOT: {settings.STATIC_ROOT}")
    print(f"📋 STATICFILES_DIRS: {settings.STATICFILES_DIRS}")
    print()
    
    # Check if static directories exist
    print("📁 Directory Existence Check:")
    for static_dir in settings.STATICFILES_DIRS:
        exists = os.path.exists(static_dir)
        print(f"   {static_dir}: {'✅ EXISTS' if exists else '❌ NOT FOUND'}")
        if exists:
            try:
                files = os.listdir(static_dir)
                print(f"      Contents: {files}")
            except Exception as e:
                print(f"      Error reading directory: {e}")
    
    static_root_exists = os.path.exists(settings.STATIC_ROOT)
    print(f"   {settings.STATIC_ROOT}: {'✅ EXISTS' if static_root_exists else '❌ NOT FOUND'}")
    print()
    
    # Check specific files
    print("🔍 Finding Specific Static Files:")
    test_files = ['css/style.css', 'js/main.js', 'img/logo.png']
    
    for file_path in test_files:
        print(f"   Looking for: {file_path}")
        try:
            found = finders.find(file_path)
            if found:
                print(f"      ✅ Found at: {found}")
            else:
                print(f"      ❌ Not found")
        except Exception as e:
            print(f"      ❌ Error: {e}")
    print()
    
    # Check current working directory
    print(f"💼 Current Working Directory: {os.getcwd()}")
    print(f"🐍 Python Path: {sys.path[:3]}...")  # Show first 3 entries
    print()
    
    # List actual files in static directory
    print("📋 Actual Files in Static Directory:")
    for static_dir in settings.STATICFILES_DIRS:
        if os.path.exists(static_dir):
            print(f"   Directory: {static_dir}")
            for root, dirs, files in os.walk(static_dir):
                level = root.replace(static_dir, '').count(os.sep)
                indent = ' ' * 2 * (level + 1)
                print(f"{indent}{os.path.basename(root)}/")
                subindent = ' ' * 2 * (level + 2)
                for file in files:
                    print(f"{subindent}{file}")
    print()
    
    print("🚀 Recommendations:")
    if not any(os.path.exists(d) for d in settings.STATICFILES_DIRS):
        print("   ❌ No static directories found!")
        print("   📋 Make sure you've uploaded the 'static' folder to your server")
        print("   📋 Check that the path is correct relative to manage.py")
    else:
        print("   ✅ Static directories found")
        print("   📋 Try running: python manage.py collectstatic --noinput --clear")
        print("   📋 Then check if files appear in staticfiles/ directory")

if __name__ == '__main__':
    debug_static_files()
