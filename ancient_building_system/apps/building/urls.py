"""
apps/building/urls.py
建筑模块路由
"""
from django.urls import path
from apps.building import views

urlpatterns = [
    path('models',             views.building_model_list, name='building_model_list'),
    path('models/<path:filename>', views.building_model_file, name='building_model_file'),
    path('list',             views.building_list,   name='building_list'),    # GET  列表
    path('create',           views.building_create, name='building_create'),  # POST 新增
    path('<int:pk>/',        views.building_detail, name='building_detail'),  # GET  详情
    path('<int:pk>/update',  views.building_update, name='building_update'),  # POST 修改
    path('<int:pk>/delete',  views.building_delete, name='building_delete'),  # POST 删除
]
