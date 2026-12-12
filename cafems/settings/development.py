"""
CafeMS – Development Settings
"""
from .base import *  # noqa: F401, F403

DEBUG = env.bool("DEBUG", default=True)  # noqa: F405

# Faster password hashing in development
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
