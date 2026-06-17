"""
ancient_building_system/utils.py
公共工具函数
"""

import json
import logging
from functools import wraps
from django.http import JsonResponse
from apps.user.models import User

logger = logging.getLogger('ancient_building')


def resp_ok(data=None, msg='success'):
    """统一成功响应"""
    return JsonResponse({'status': 'success', 'msg': msg, 'data': data})


def resp_err(msg='error', code=400):
    """统一错误响应"""
    return JsonResponse({'status': 'error', 'msg': msg, 'data': None}, status=code)


def parse_body(request):
    """解析请求体 JSON，返回 dict；解析失败返回 None"""
    try:
        return json.loads(request.body)
    except (json.JSONDecodeError, Exception):
        return None


def login_required_custom(view_func):
    """
    简单 session 登录校验装饰器。
    未登录返回 401，已登录则在 request.current_user_id / request.current_role 注入用户信息。
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user_id = request.session.get('user_id')
        if not user_id:
            return resp_err('请先登录', 401)
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            request.session.flush()
            return resp_err('用户不存在，请重新登录', 401)
        request.current_user_id = user_id
        request.current_role = user.role
        if request.session.get('role') != user.role:
            request.session['role'] = user.role
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """管理员权限校验装饰器（叠加在 login_required_custom 之后使用）"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user_id = request.session.get('user_id')
        if not user_id:
            return resp_err('请先登录', 401)
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            request.session.flush()
            return resp_err('用户不存在，请重新登录', 401)
        if request.session.get('role') != user.role:
            request.session['role'] = user.role
        if user.role != 'admin':
            return resp_err('权限不足，需要管理员角色', 403)
        request.current_user_id = user_id
        request.current_role = user.role
        return view_func(request, *args, **kwargs)
    return wrapper
