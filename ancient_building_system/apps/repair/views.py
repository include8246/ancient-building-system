"""
apps/repair/views.py
修缮记录：新增 / 查询 / 详情 / 删除
"""

import logging
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from apps.repair.models import Repair
from apps.component.models import Component
from apps.disease.models import Disease
from apps.user.models import User
from ancient_building_system.utils import (
    resp_ok, resp_err, parse_body, login_required_custom, admin_required
)

logger = logging.getLogger('ancient_building')


def _repair_to_dict(r):
    """Repair 序列化"""
    return {
        'id': r.id,
        'component_id': r.component_id,
        'component_name': r.component.name,
        'component_code': r.component.code,
        'disease_id': r.disease_id,
        'disease_type': r.disease.type if r.disease else None,
        'method': r.method,
        'operator_id': r.operator_id,
        'operator_name': r.operator.username if r.operator else None,
        'date': str(r.date),
        'remark': r.remark,
    }


@require_http_methods(['GET'])
def repair_list(request):
    """
    修缮记录列表（支持按构件/操作人/方式筛选）
    GET /api/repair/list?component_id=&operator_id=&method=
    """
    qs = Repair.objects.select_related('component', 'disease', 'operator').all()

    component_id = request.GET.get('component_id', '').strip()
    operator_id  = request.GET.get('operator_id', '').strip()
    method       = request.GET.get('method', '').strip()

    if component_id:
        qs = qs.filter(component_id=component_id)
    if operator_id:
        qs = qs.filter(operator_id=operator_id)
    if method:
        qs = qs.filter(method=method)

    return resp_ok([_repair_to_dict(r) for r in qs])


@require_http_methods(['GET'])
def repair_detail(request, pk):
    """
    修缮记录详情
    GET /api/repair/<pk>/
    """
    try:
        r = Repair.objects.select_related('component', 'disease', 'operator').get(pk=pk)
    except Repair.DoesNotExist:
        return resp_err('修缮记录不存在', 404)
    return resp_ok(_repair_to_dict(r))


@login_required_custom
@csrf_exempt
@require_http_methods(['POST'])
def repair_create(request):
    """
    新增修缮记录
    POST /api/repair/create
    Body: { "component_id", "method", "date",
            "disease_id"?(可选), "operator_id"?(可选), "remark"? }
    """
    data = parse_body(request)
    if not data:
        return resp_err('请求体格式错误')

    required = ('component_id', 'method', 'date')
    missing = [f for f in required if not str(data.get(f, '')).strip()]
    if missing:
        return resp_err(f'缺少必填字段：{", ".join(missing)}')

    try:
        component = Component.objects.get(pk=data['component_id'])
    except Component.DoesNotExist:
        return resp_err('关联构件不存在')

    # 可选：关联病害
    disease = None
    if data.get('disease_id'):
        try:
            disease = Disease.objects.get(pk=data['disease_id'])
        except Disease.DoesNotExist:
            return resp_err('关联病害记录不存在')

    # 可选：指定操作人，默认取当前登录用户
    operator = None
    operator_id = data.get('operator_id') or request.current_user_id
    if operator_id:
        try:
            operator = User.objects.get(pk=operator_id)
        except User.DoesNotExist:
            return resp_err('操作人用户不存在')

    r = Repair.objects.create(
        component=component,
        disease=disease,
        method=data['method'].strip(),
        operator=operator,
        date=data['date'],
        remark=data.get('remark', ''),
    )
    logger.info(f'新增修缮记录: id={r.id} component={component.code}')
    return resp_ok(_repair_to_dict(r), '记录成功')


@admin_required
@csrf_exempt
@require_http_methods(['POST'])
def repair_delete(request, pk):
    """
    删除修缮记录（仅管理员）
    POST /api/repair/<pk>/delete
    """
    try:
        r = Repair.objects.get(pk=pk)
    except Repair.DoesNotExist:
        return resp_err('修缮记录不存在', 404)

    r.delete()
    logger.warning(f'删除修缮记录: id={pk}')
    return resp_ok(msg='修缮记录已删除')
