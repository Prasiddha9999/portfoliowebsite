from django.apps import AppConfig
import os
import sys


class MainConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'main'
    
    def ready(self):
        """Called when Django starts"""
        # Only run once when the main process starts (not in reloader subprocess)
        # RUN_MAIN is set by Django's runserver command for the main process
        if os.environ.get('RUN_MAIN') == 'true':
            try:
                # Import here to avoid circular imports
                import importlib.util
                from pathlib import Path
                
                # Get the update_agent_data module
                update_script = Path(__file__).resolve().parent.parent / 'update_agent_data.py'
                spec = importlib.util.spec_from_file_location("update_agent_data", update_script)
                update_module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(update_module)
                
                # Call the update function
                update_module.update_agent_data()
            except Exception as e:
                # Don't fail if update fails, but log it
                import traceback
                print(f"Note: Could not update agent data on startup: {e}")
                if os.environ.get('DEBUG', '').lower() == 'true':
                    traceback.print_exc()
