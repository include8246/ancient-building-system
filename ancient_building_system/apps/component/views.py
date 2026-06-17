"""
apps/component/views.py
构件 CRUD + 条件筛选（核心模块）
"""

import logging
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from apps.component.models import Component
from apps.building.models import Building
from ancient_building_system.utils import (
    resp_ok, resp_err, parse_body, login_required_custom, admin_required
)

logger = logging.getLogger('ancient_building')


def _component_to_dict(c):
    """Component 序列化"""
    return {
        'id': c.id,
        'building_id': c.building_id,
        'building_name': c.building.name,
        'code': c.code,
        'name': c.name,
        'type': c.type,
        'material': c.material,
        'size_info': c.size_info,
        'coord_xyz': c.coord_xyz,
        'model_path': c.model_path,
    }


@require_http_methods(['GET'])
def component_list(request):
    """
    构件列表（支持多条件筛选）
    GET /api/component/list?building_id=&type=&material=&code=&name=
    """
    qs = Component.objects.select_related('building').all()

    building_id = request.GET.get('building_id', '').strip()
    ctype       = request.GET.get('type', '').strip()
    material    = request.GET.get('material', '').strip()
    code        = request.GET.get('code', '').strip()
    name        = request.GET.get('name', '').strip()

    if building_id:
        qs = qs.filter(building_id=building_id)
    if ctype:
        qs = qs.filter(type=ctype)
    if material:
        qs = qs.filter(material=material)
    if code:
        qs = qs.filter(code__icontains=code)
    if name:
        qs = qs.filter(name__icontains=name)

    return resp_ok([_component_to_dict(c) for c in qs])


@require_http_methods(['GET'])
def component_detail(request, pk):
    """
    构件详情
    GET /api/component/<pk>/
    """
    try:
        c = Component.objects.select_related('building').get(pk=pk)
    except Component.DoesNotExist:
        return resp_err('构件不存在', 404)
    return resp_ok(_component_to_dict(c))


@login_required_custom
@csrf_exempt
@require_http_methods(['POST'])
def component_create(request):
    """
    新增构件
    POST /api/component/create
    Body: { "building_id", "code", "name", "type", "material",
            "size_info"?, "coord_xyz"?, "model_path"? }
    """
    data = parse_body(request)
    if not data:
        return resp_err('请求体格式错误')

    required = ('building_id', 'code', 'name', 'type', 'material')
    missing = [f for f in required if not str(data.get(f, '')).strip()]
    if missing:
        return resp_err(f'缺少必填字段：{", ".join(missing)}')

    try:
        building = Building.objects.get(pk=data['building_id'])
    except Building.DoesNotExist:
        return resp_err('关联建筑不存在')

    if Component.objects.filter(code=data['code'].strip()).exists():
        return resp_err('构件编码已存在')

    c = Component.objects.create(
        building=building,
        code=data['code'].strip(),
        name=data['name'].strip(),
        type=data['type'].strip(),
        material=data['material'].strip(),
        size_info=data.get('size_info', ''),
        coord_xyz=data.get('coord_xyz', ''),
        model_path=data.get('model_path', ''),
    )
    logger.info(f'新增构件: id={c.id} code={c.code}')
    return resp_ok(_component_to_dict(c), '创建成功')


@login_required_custom
@csrf_exempt
@require_http_methods(['POST'])
def component_update(request, pk):
    """
    修改构件
    POST /api/component/<pk>/update
    """
    try:
        c = Component.objects.select_related('building').get(pk=pk)
    except Component.DoesNotExist:
        return resp_err('构件不存在', 404)

    data = parse_body(request)
    if not data:
        return resp_err('请求体格式错误')

    # 若更换所属建筑
    if 'building_id' in data:
        try:
            c.building = Building.objects.get(pk=data['building_id'])
        except Building.DoesNotExist:
            return resp_err('关联建筑不存在')

    # 若修改编码需检查唯一性
    if 'code' in data and data['code'].strip() != c.code:
        if Component.objects.filter(code=data['code'].strip()).exists():
            return resp_err('构件编码已存在')
        c.code = data['code'].strip()

    for field in ('name', 'type', 'material', 'size_info', 'coord_xyz', 'model_path'):
        if field in data:
            setattr(c, field, data[field])
    c.save()
    logger.info(f'修改构件: id={c.id}')
    return resp_ok(_component_to_dict(c), '更新成功')


@admin_required
@csrf_exempt
@require_http_methods(['POST'])
def component_delete(request, pk):
    """
    删除构件（仅管理员）
    POST /api/component/<pk>/delete
    """
    try:
        c = Component.objects.get(pk=pk)
    except Component.DoesNotExist:
        return resp_err('构件不存在', 404)

    code = c.code
    c.delete()
    logger.warning(f'删除构件: id={pk} code={code}')
    return resp_ok(msg=f'构件「{code}」已删除')
