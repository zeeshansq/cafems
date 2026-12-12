"""CafeMS – WSGI Application"""
import os
from pathlib import Path
import environ
from django.core.wsgi import get_wsgi_application

env_file = Path(__file__).resolve().parent.parent / ".env"
if env_file.exists():
    environ.Env.read_env(env_file)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cafems.settings.development")
application = get_wsgi_application()
