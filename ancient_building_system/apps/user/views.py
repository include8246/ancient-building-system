"""
apps/user/views.py
用户管理：注册 / 登录 / 登出 / 当前用户信息
"""

import logging
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import make_password, check_password

from apps.user.models import User
from ancient_building_system.utils import resp_ok, resp_err, parse_body, login_required_custom, admin_required

logger = logging.getLogger('ancient_building')


@csrf_exempt
@require_http_methods(['POST'])
def register(request):
    """
    用户注册
    POST /api/user/register
    Body: { "username": "", "password": "", "phone": "", "role": "user" }
    """
    data = parse_body(request)
    if not data:
        return resp_err('请求体格式错误，需要 JSON')

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    if not username or not password:
        return resp_err('用户名和密码不能为空')

    if User.objects.filter(username=username).exists():
        return resp_err('用户名已存在')

    # 注册时强制为普通用户，防止自注册管理员
    role = 'user'

    user = User.objects.create(
        username=username,
        password=make_password(password),   # 哈希存储
        phone=data.get('phone', ''),
        role=role,
    )
    logger.info(f'新用户注册: {username} role={role}')
    return resp_ok({'id': user.id, 'username': user.username, 'role': user.role}, '注册成功')


@csrf_exempt
@require_http_methods(['POST'])
def login(request):
    """
    用户登录（基于 Django session）
    POST /api/user/login
    Body: { "username": "", "password": "" }
    """
    data = parse_body(request)
    if not data:
        return resp_err('请求体格式错误，需要 JSON')

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    if not username or not password:
        return resp_err('用户名和密码不能为空')

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return resp_err('用户名或密码错误')

    if not check_password(password, user.password):
        return resp_err('用户名或密码错误')

    # 写入 session
    request.session['user_id'] = user.id
    request.session['username'] = user.username
    request.session['role'] = user.role
    request.session.set_expiry(60 * 60 * 8)    # 8 小时有效

    logger.info(f'用户登录: {username}')
    return resp_ok({'id': user.id, 'username': user.username, 'role': user.role}, '登录成功')


@csrf_exempt
@require_http_methods(['POST'])
def logout(request):
    """
    登出
    POST /api/user/logout
    """
    request.session.flush()
    return resp_ok(msg='已登出')


@login_required_custom
@require_http_methods(['GET'])
def current_user(request):
    """
    获取当前登录用户信息
    GET /api/user/me
    """
    try:
        user = User.objects.get(id=request.current_user_id)
    except User.DoesNotExist:
        return resp_err('用户不存在', 404)

    return resp_ok({
        'id': user.id,
        'username': user.username,
        'role': user.role,
        'phone': user.phone,
        'create_time': user.create_time.strftime('%Y-%m-%d %H:%M:%S'),
    })


@admin_required
@require_http_methods(['GET'])
def user_list(request):
    """
    用户列表（仅管理员）
    GET /api/user/list
    """
    users = User.objects.all().order_by('id')
    return resp_ok([{
        'id': u.id,
        'username': u.username,
        'role': u.role,
        'phone': u.phone,
        'create_time': u.create_time.strftime('%Y-%m-%d %H:%M:%S'),
    } for u in users])


@csrf_exempt
@admin_required
@require_http_methods(['POST'])
def user_update_role(request, pk):
    """
    修改用户角色（仅管理员）
    POST /api/user/<pk>/role
    Body: { "role": "admin" | "user" }
    """
    if pk == request.current_user_id:
        return resp_err('不能修改自己的角色')
    data = parse_body(request)
    if not data:
        return resp_err('请求体格式错误')
    role = data.get('role')
    if role not in ('admin', 'user'):
        return resp_err('角色值无效')
    try:
        user = User.objects.get(id=pk)
    except User.DoesNotExist:
        return resp_err('用户不存在', 404)
    user.role = role
    user.save(update_fields=['role'])
    logger.info(f'管理员 {request.current_user_id} 修改用户 {pk} 角色为 {role}')
    return resp_ok(msg='角色已更新')


@csrf_exempt
@admin_required
@require_http_methods(['POST'])
def user_delete(request, pk):
    """
    删除用户（仅管理员，不能删除自己）
    POST /api/user/<pk>/delete
    """
    if pk == request.current_user_id:
        return resp_err('不能删除自己')
    try:
        user = User.objects.get(id=pk)
    except User.DoesNotExist:
        return resp_err('用户不存在', 404)
    username = user.username
    user.delete()
    logger.info(f'管理员 {request.current_user_id} 删除用户 {pk} ({username})')
    return resp_ok(msg='用户已删除')
