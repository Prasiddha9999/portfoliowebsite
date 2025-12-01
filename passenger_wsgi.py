import sys
import os

# Full path to your Portfolio directory
project_home = '/home/regmipra/Portfolio'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Set Django settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'Portfolio.settings'  # Fixed: should be 'Portfolio' not 'portfolio'

# Set Google API Key for Chat Agent
# Get your API key from: https://makersuite.google.com/app/apikey
# For Passenger, setting it here ensures it's available to the application
# The code checks environment variables first, then falls back to this setting
if not os.environ.get('GOOGLE_API_KEY') and not os.environ.get('GEMINI_API_KEY'):
    # Set the API key (same one that works locally)
    os.environ['GOOGLE_API_KEY'] = 'REMOVED_GOOGLE_API_KEY'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()


