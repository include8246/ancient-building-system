"""
apps/component/urls.py
构件模块路由
"""
from django.urls import path
from apps.component import views

urlpatterns = [
    path('list',             views.component_list,   name='component_list'),    # GET  列表+筛选
    path('create',           views.component_create, name='component_create'),  # POST 新增
    path('<int:pk>/',        views.component_detail, name='component_detail'),  # GET  详情
    path('<int:pk>/update',  views.component_update, name='component_update'),  # POST 修改
    path('<int:pk>/delete',  views.component_delete, name='component_delete'),  # POST 删除
]
