from django.contrib import admin

from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'role', 'phone', 'create_time')
    list_filter = ('role', 'create_time')
    search_fields = ('username', 'phone')
    ordering = ('id',)
