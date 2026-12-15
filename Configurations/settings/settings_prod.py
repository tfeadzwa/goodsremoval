import os

os.environ.setdefault("DEBUG", "0")

from .base_settings import *

MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
WHITENOISE_ROOT = str(ANGULAR_DIST)
