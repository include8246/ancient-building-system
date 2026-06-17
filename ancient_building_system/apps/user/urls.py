"""
apps/user/urls.py
用户模块路由
"""
from django.urls import path
from apps.user import views

urlpatterns = [
    path('register',          views.register,          name='user_register'),   # POST 注册
    path('login',             views.login,             name='user_login'),       # POST 登录
    path('logout',            views.logout,            name='user_logout'),      # POST 登出
    path('me',                views.current_user,      name='user_me'),          # GET  当前用户
    path('list',              views.user_list,         name='user_list'),         # GET  用户列表（管理员）
    path('<int:pk>/role',     views.user_update_role,  name='user_update_role'), # POST 修改角色（管理员）
    path('<int:pk>/delete',   views.user_delete,       name='user_delete'),      # POST 删除用户（管理员）
]
