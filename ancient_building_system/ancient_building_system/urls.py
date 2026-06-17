"""
ancient_building_system/urls.py
项目根路由
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # 各业务模块 API 路由（后续在各 app 的 urls.py 中实现）
    path('api/user/',      include('apps.user.urls')),
    path('api/building/',  include('apps.building.urls')),
    path('api/component/', include('apps.component.urls')),
    path('api/disease/',   include('apps.disease.urls')),
    path('api/repair/',    include('apps.repair.urls')),
]

# 开发环境下提供媒体文件访问
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
