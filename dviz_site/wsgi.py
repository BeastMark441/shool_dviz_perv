import os

from django.core.wsgi import get_wsgi_application

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dviz_site.settings")

application = get_wsgi_application()

