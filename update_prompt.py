#!/usr/bin/env python
"""
Standalone script to update PORTFOLIO_DATA in agent.py with latest data from database.

Usage:
    python update_prompt.py
    
Or as Django management command:
    python manage.py update_prompt
"""

import os
import sys
import django

# Setup Django
if __name__ == '__main__':
    # Add the project directory to the path
    project_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_dir)
    
    # Set the Django settings module
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Portfolio.settings')
    
    # Setup Django
    django.setup()

# Now import Django modules
from django.core.management import call_command

if __name__ == '__main__':
    print("Updating PORTFOLIO_DATA in agent.py with latest database data...")
    print("=" * 60)
    
    try:
        call_command('update_prompt')
        print("\n" + "=" * 60)
        print("Update completed successfully!")
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        sys.exit(1)

