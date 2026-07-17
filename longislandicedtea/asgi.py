import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "longislandicedtea.settings")

application = get_asgi_application()
