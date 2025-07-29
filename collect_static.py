#!/usr/bin/env python
"""
Simple script to collect static files for production deployment
Run this script after uploading your code to the server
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

from django.core.management import execute_from_command_line

if __name__ == '__main__':
    print("🚀 Collecting static files for production...")
    try:
        execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])
        print("✅ Static files collected successfully!")
        print("📁 Static files are now in the 'staticfiles' directory")
        print("🌐 Your website should now load CSS, JS, and images properly")
    except Exception as e:
        print(f"❌ Error collecting static files: {e}")
        sys.exit(1)
