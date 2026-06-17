"""
apps/disease/views.py
病害记录：新增 / 查询历史 / 详情 / 删除
"""

import logging
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from apps.disease.models import Disease
from apps.component.models import Component
from ancient_building_system.utils import (
    resp_ok, resp_err, parse_body, login_required_custom, admin_required
)

logger = logging.getLogger('ancient_building')


def _disease_to_dict(d):
    """Disease 序列化"""
    return {
        'id': d.id,
        'component_id': d.component_id,
        'component_name': d.component.name,
        'component_code': d.component.code,
        'type': d.type,
        'severity': d.severity,
        'photo': d.photo,
        'check_date': str(d.check_date),
        'detail': d.detail,
    }


@require_http_methods(['GET'])
def disease_list(request):
    """
    病害记录列表（支持按构件/类型/严重程度筛选）
    GET /api/disease/list?component_id=&type=&severity=
    """
    qs = Disease.objects.select_related('component').all()

    component_id = request.GET.get('component_id', '').strip()
    dtype        = request.GET.get('type', '').strip()
    severity     = request.GET.get('severity', '').strip()

    if component_id:
        qs = qs.filter(component_id=component_id)
    if dtype:
        qs = qs.filter(type=dtype)
    if severity:
        qs = qs.filter(severity=severity)

    return resp_ok([_disease_to_dict(d) for d in qs])


@require_http_methods(['GET'])
def disease_detail(request, pk):
    """
    病害详情
    GET /api/disease/<pk>/
    """
    try:
        d = Disease.objects.select_related('component').get(pk=pk)
    except Disease.DoesNotExist:
        return resp_err('病害记录不存在', 404)
    return resp_ok(_disease_to_dict(d))


@login_required_custom
@csrf_exempt
@require_http_methods(['POST'])
def disease_create(request):
    """
    新增病害记录
    POST /api/disease/create
    Body: { "component_id", "type", "severity", "check_date",
            "photo"?, "detail"? }
    """
    data = parse_body(request)
    if not data:
        return resp_err('请求体格式错误')

    required = ('component_id', 'type', 'severity', 'check_date')
    missing = [f for f in required if not str(data.get(f, '')).strip()]
    if missing:
        return resp_err(f'缺少必填字段：{", ".join(missing)}')

    try:
        component = Component.objects.get(pk=data['component_id'])
    except Component.DoesNotExist:
        return resp_err('关联构件不存在')

    d = Disease.objects.create(
        component=component,
        type=data['type'].strip(),
        severity=data['severity'].strip(),
        check_date=data['check_date'],
        photo=data.get('photo', ''),
        detail=data.get('detail', ''),
    )
    logger.info(f'新增病害记录: id={d.id} component={component.code}')
    return resp_ok(_disease_to_dict(d), '记录成功')


@admin_required
@csrf_exempt
@require_http_methods(['POST'])
def disease_delete(request, pk):
    """
    删除病害记录（仅管理员）
    POST /api/disease/<pk>/delete
    注意：关联的修缮记录中 disease_id 会自动置 NULL（SET_NULL）
    """
    try:
        d = Disease.objects.get(pk=pk)
    except Disease.DoesNotExist:
        return resp_err('病害记录不存在', 404)

    d.delete()
    logger.warning(f'删除病害记录: id={pk}')
    return resp_ok(msg='病害记录已删除')
