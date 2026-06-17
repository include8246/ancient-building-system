"""
apps/repair/urls.py
修缮模块路由
"""
from django.urls import path
from apps.repair import views

urlpatterns = [
    path('list',            views.repair_list,   name='repair_list'),    # GET  列表+筛选
    path('create',          views.repair_create, name='repair_create'),  # POST 新增
    path('<int:pk>/',       views.repair_detail, name='repair_detail'),  # GET  详情
    path('<int:pk>/delete', views.repair_delete, name='repair_delete'),  # POST 删除
]
