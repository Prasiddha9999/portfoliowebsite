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
os.environ['GOOGLE_API_KEY'] = 'REMOVED_GOOGLE_API_KEY'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()


