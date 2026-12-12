"""CafeMS – Celery App Configuration."""
import os
from pathlib import Path
import environ
from celery import Celery

env_file = Path(__file__).resolve().parent.parent / ".env"
if env_file.exists():
    environ.Env.read_env(env_file)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cafems.settings.development")

app = Celery("cafems")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f"Request: {self.request!r}")
