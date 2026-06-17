from django.apps import AppConfig

class ComponentConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.component'
    verbose_name = '构件管理'
