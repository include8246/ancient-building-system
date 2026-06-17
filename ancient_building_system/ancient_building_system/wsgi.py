"""
ancient_building_system/wsgi.py
WSGI 入口（用于生产部署，如 Gunicorn + Nginx）
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ancient_building_system.settings')
application = get_wsgi_application()
