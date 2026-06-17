"""
apps/building/views.py
??? CRUD??? / ?? / ?? / ?? / ??
"""

import logging
from pathlib import Path
from urllib.parse import quote

from django.conf import settings
from django.http import FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from apps.building.models import Building
from ancient_building_system.utils import (
    admin_required,
    login_required_custom,
    parse_body,
    resp_err,
    resp_ok,
)

logger = logging.getLogger('ancient_building')


def _model_library_dir() -> Path:
    return Path(getattr(settings, 'MODEL_LIBRARY_DIR', settings.BASE_DIR / 'model')).resolve()


def _build_model_url(filename: str) -> str:
    return f"/api/building/models/{quote(filename)}"


def _resolve_model_file(filename: str) -> Path | None:
    model_dir = _model_library_dir()
    target = (model_dir / filename).resolve()
    if target.parent != model_dir or not target.exists() or not target.is_file():
        return None
    return target


def _get_available_model_files() -> list[Path]:
    model_dir = _model_library_dir()
    if not model_dir.exists():
        return []
    return sorted(model_dir.glob('*.glb'), key=lambda item: item.name)


def _guess_building_model_path(building: Building) -> str:
    available_names = {path.name for path in _get_available_model_files()}
    preferred_name = f'{building.name}.glb'
    if preferred_name in available_names:
        return _build_model_url(preferred_name)

    raw_model_path = (
        building.components.exclude(model_path__isnull=True)
        .exclude(model_path__exact='')
        .values_list('model_path', flat=True)
        .first()
    )
    if raw_model_path:
        filename = Path(str(raw_model_path)).name
        if filename in available_names:
            return _build_model_url(filename)
        return str(raw_model_path)
    return ''


def _building_to_dict(b: Building) -> dict:
    """Building ????????"""
    return {
        'id': b.id,
        'name': b.name,
        'era': b.era,
        'type': b.type,
        'address': b.address,
        'description': b.description,
        'model_path': _guess_building_model_path(b),
    }


@require_http_methods(['GET'])
def building_model_list(request):
    """?? GLB ????"""
    files = _get_available_model_files()
    return resp_ok([
        {
            'name': file.name,
            'label': file.stem,
            'url': _build_model_url(file.name),
            'size_bytes': file.stat().st_size,
            'updated_at': file.stat().st_mtime,
        }
        for file in files
    ])


@require_http_methods(['GET'])
def building_model_file(request, filename):
    """??????"""
    target = _resolve_model_file(filename)
    if not target:
        return resp_err('???????', 404)

    response = FileResponse(target.open('rb'), content_type='model/gltf-binary')
    response['Content-Length'] = target.stat().st_size
    response['Content-Disposition'] = f'inline; filename="{quote(target.name)}"'
    return response


@require_http_methods(['GET'])
def building_list(request):
    """
    ??????????/??/???????
    GET /api/building/list?name=&era=&type=
    """
    qs = Building.objects.all()

    name = request.GET.get('name', '').strip()
    era = request.GET.get('era', '').strip()
    btype = request.GET.get('type', '').strip()

    if name:
        qs = qs.filter(name__icontains=name)
    if era:
        qs = qs.filter(era=era)
    if btype:
        qs = qs.filter(type=btype)

    return resp_ok([_building_to_dict(b) for b in qs])


@require_http_methods(['GET'])
def building_detail(request, pk):
    """
    ????
    GET /api/building/<pk>/
    """
    try:
        b = Building.objects.get(pk=pk)
    except Building.DoesNotExist:
        return resp_err('?????', 404)
    return resp_ok(_building_to_dict(b))


@login_required_custom
@csrf_exempt
@require_http_methods(['POST'])
def building_create(request):
    """
    ????
    POST /api/building/create
    Body: { "name", "era", "type", "address", "description" }
    """
    data = parse_body(request)
    if not data:
        return resp_err('???????')

    name = data.get('name', '').strip()
    era = data.get('era', '').strip()
    btype = data.get('type', '').strip()
    address = data.get('address', '').strip()
    if not all([name, era, btype, address]):
        return resp_err('name/era/type/address ????')

    b = Building.objects.create(
        name=name,
        era=era,
        type=btype,
        address=address,
        description=data.get('description', ''),
    )
    logger.info(f'????: id={b.id} name={b.name}')
    return resp_ok(_building_to_dict(b), '????')


@login_required_custom
@csrf_exempt
@require_http_methods(['POST'])
def building_update(request, pk):
    """
    ????
    POST /api/building/<pk>/update
    Body: ??????????????
    """
    try:
        b = Building.objects.get(pk=pk)
    except Building.DoesNotExist:
        return resp_err('?????', 404)

    data = parse_body(request)
    if not data:
        return resp_err('???????')

    for field in ('name', 'era', 'type', 'address', 'description'):
        if field in data:
            setattr(b, field, data[field])
    b.save()
    logger.info(f'????: id={b.id}')
    return resp_ok(_building_to_dict(b), '????')


@admin_required
@csrf_exempt
@require_http_methods(['POST'])
def building_delete(request, pk):
    """
    ??????????
    POST /api/building/<pk>/delete
    ????????????????????
    """
    try:
        b = Building.objects.get(pk=pk)
    except Building.DoesNotExist:
        return resp_err('?????', 404)

    name = b.name
    b.delete()
    logger.warning(f'????: id={pk} name={name}')
    return resp_ok(msg=f'???{name}????')
