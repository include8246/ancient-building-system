"""
apps/disease/urls.py
病害模块路由
"""
from django.urls import path
from apps.disease import views

urlpatterns = [
    path('list',            views.disease_list,   name='disease_list'),    # GET  列表+筛选
    path('create',          views.disease_create, name='disease_create'),  # POST 新增
    path('<int:pk>/',       views.disease_detail, name='disease_detail'),  # GET  详情
    path('<int:pk>/delete', views.disease_delete, name='disease_delete'),  # POST 删除
]
