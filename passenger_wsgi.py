import os
import sys

# Point to the parent directory of the Django project
project_root = "/home/regmipra/Portfolio"
sys.path.insert(0, project_root)

# Point to the Django project folder
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Portfolio.settings")

# The code checks environment variables first, then falls back to this setting

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
