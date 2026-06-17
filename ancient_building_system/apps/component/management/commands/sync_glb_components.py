import json
import re
import struct
from collections import defaultdict
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from apps.building.models import Building
from apps.component.models import Component
from apps.disease.models import Disease
from apps.repair.models import Repair


def read_glb_json(glb_path: Path) -> dict:
    with glb_path.open("rb") as f:
        magic, version, _length = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise ValueError(f"不是有效的 GLB 文件: {glb_path}")
        if version != 2:
            raise ValueError(f"仅支持 glTF 2.0，当前版本: {version}")

        chunk_length, chunk_type = struct.unpack("<I4s", f.read(8))
        if chunk_type != b"JSON":
            raise ValueError("GLB 第一个数据块不是 JSON")

        return json.loads(f.read(chunk_length).decode("utf-8"))


def normalize_component_name(name: str) -> str:
    text = (name or "").strip()
    text = re.sub(r"\.\d+/\d+#\d+/\d+$", "", text)
    text = re.sub(r"#\d+/\d+$", "", text)
    text = re.sub(r"/\d+$", "", text)
    text = re.sub(r"\.\d+$", "", text)
    return text.strip()


def infer_component_type(name: str) -> str:
    n = name or ""

    if any(k in n for k in ["斗栱", "斗拱", "栱", "昂", "翘", "科"]):
        return "斗拱"
    if any(k in n for k in ["柱", "柱础", "柱顶石"]):
        return "柱"
    if any(k in n for k in ["梁", "桁", "仔角梁", "老角梁"]):
        return "梁"
    if "檩" in n:
        return "檩"
    if any(k in n for k in ["椽", "飞椽"]):
        return "椽"
    if any(k in n for k in ["枋", "额", "槛框", "平板枋"]):
        return "枋"
    if any(k in n for k in ["门", "窗", "隔扇", "槛窗"]):
        return "门窗"
    if any(k in n for k in ["墙", "山花板", "博缝板", "望板"]):
        return "墙体"
    if any(k in n for k in ["台明", "台基", "柱础", "踏跺"]):
        return "台基"
    if any(k in n for k in ["瓦", "脊", "兽", "吻", "屋面", "连檐", "里口木"]):
        return "屋面"
    return "其他"


def infer_component_material(name: str, component_type: str) -> str:
    n = name or ""

    if any(k in n for k in ["石", "柱础", "柱顶石", "台明", "踏跺"]):
        return "石"
    if any(k in n for k in ["砖", "墙"]):
        return "砖"
    if any(k in n for k in ["瓦", "脊", "兽", "吻"]):
        return "琉璃"
    if component_type in {"柱", "梁", "斗拱", "檩", "椽", "枋", "门窗"}:
        return "木"
    if component_type == "台基":
        return "石"
    if component_type == "屋面":
        return "琉璃"
    return "其他"


def format_coord(node: dict) -> str:
    translation = node.get("translation")
    if not isinstance(translation, list) or len(translation) != 3:
        return ""
    return ",".join(f"{float(v):.6f}".rstrip("0").rstrip(".") for v in translation)


def should_keep_component(name: str) -> bool:
    text = (name or "").strip()
    if not text:
        return False

    excluded_keywords = [
        "彩画",
        "异色",
        "定位线",
        "坡线",
        "瓦口线",
        "曲线",
        "bevel",
    ]
    if any(keyword.lower() in text.lower() for keyword in excluded_keywords):
        return False

    if re.match(r"^\d+-.*层$", text):
        return False

    return True


def collect_component_rows(gltf: dict, model_url: str, code_prefix: str) -> list[dict]:
    nodes = gltf.get("nodes", [])
    meshes = gltf.get("meshes", [])

    raw_map = defaultdict(
        lambda: {
            "raw_name": "",
            "normalized_name": "",
            "node_count": 0,
            "node_mesh_count": 0,
            "mesh_count": 0,
            "coord_xyz": "",
        }
    )

    for node in nodes:
        name = (node.get("name") or "").strip()
        if not name:
            continue
        item = raw_map[name]
        item["raw_name"] = name
        item["normalized_name"] = normalize_component_name(name)
        item["node_count"] += 1
        if "mesh" in node:
            item["node_mesh_count"] += 1
        if not item["coord_xyz"]:
            item["coord_xyz"] = format_coord(node)

    for mesh in meshes:
        name = (mesh.get("name") or "").strip()
        if not name:
            continue
        item = raw_map[name]
        item["raw_name"] = name
        item["normalized_name"] = normalize_component_name(name)
        item["mesh_count"] += 1

    rows = []
    for index, raw_name in enumerate(sorted(raw_map.keys()), start=1):
        if not should_keep_component(raw_name):
            continue
        item = raw_map[raw_name]
        if item["node_mesh_count"] == 0 and item["mesh_count"] == 0:
            continue
        component_type = infer_component_type(raw_name)
        material = infer_component_material(raw_name, component_type)
        rows.append(
            {
                "code": "",
                "name": raw_name,
                "type": component_type,
                "material": material,
                "coord_xyz": item["coord_xyz"],
                "model_path": model_url,
                "size_info": json.dumps(
                    {
                        "normalized_name": item["normalized_name"],
                        "node_count": item["node_count"],
                        "node_mesh_count": item["node_mesh_count"],
                        "mesh_count": item["mesh_count"],
                        "source_model": Path(model_url).name,
                    },
                    ensure_ascii=False,
                ),
            }
        )

    for index, row in enumerate(rows, start=1):
        row["code"] = f"{code_prefix}-{index:04d}"
    return rows


class Command(BaseCommand):
    help = "根据 GLB 模型重建建筑/构件数据库，并可覆盖 fixtures。"

    def add_arguments(self, parser):
        parser.add_argument("glb_path", help="GLB 文件本地路径")
        parser.add_argument("--model-url", default="/毕设.glb", help="前端访问模型时使用的路径")
        parser.add_argument("--building-name", default="五间歇山周围廊建筑", help="导入后的建筑名称")
        parser.add_argument("--building-era", default="其他", help="建筑年代")
        parser.add_argument("--building-type", default="其他", help="建筑类型")
        parser.add_argument("--building-address", default="毕设模型库", help="建筑地址")
        parser.add_argument("--code-prefix", default="WJZWL", help="构件编码前缀")
        parser.add_argument(
            "--purge-existing",
            action="store_true",
            help="清空现有 building/component/disease/repair 数据后再导入",
        )
        parser.add_argument(
            "--write-fixtures",
            action="store_true",
            help="同时覆盖 apps/building/fixtures/buildings.json 与 apps/component/fixtures/components.json",
        )
        parser.add_argument(
            "--seed-records",
            action="store_true",
            help="导入后自动补充一批病害记录和修缮记录",
        )

    def _pick_component(self, used_ids: set[int], keywords: list[str]) -> Component | None:
        for keyword in keywords:
            qs = Component.objects.filter(name__icontains=keyword).order_by("id")
            for component in qs:
                if component.id not in used_ids:
                    used_ids.add(component.id)
                    return component
        return None

    def _seed_disease_and_repair(self) -> tuple[int, int]:
        used_ids: set[int] = set()
        disease_specs = [
            (["台明"], "风化", "一般", "2026-03-18", "台明表面局部风化起砂，边角有轻微磨损，建议进行表层加固与防水维护。"),
            (["踏跺"], "开裂", "轻微", "2026-03-18", "踏跺边缘出现细小裂缝，暂未影响承载，但需持续观察。"),
            (["柱顶石"], "风化", "轻微", "2026-03-19", "柱顶石表面存在风化和微小剥蚀现象。"),
            (["素平柱础"], "风化", "一般", "2026-03-19", "柱础受潮后局部表层粉化，建议清理并做憎水处理。"),
            (["柱子.0/0", "柱子"], "开裂", "一般", "2026-03-20", "柱身出现顺纹细裂，裂缝长度约 0.6m，需加固监测。"),
            (["额枋.0/0#0/1", "额枋"], "变形", "一般", "2026-03-20", "额枋局部下挠，疑与长期受力和含水率变化有关。"),
            (["补间斗栱.001", "补间斗栱"], "腐朽", "严重", "2026-03-21", "补间斗栱端部有明显糟朽与彩画脱落，需及时修缮。"),
            (["隔扇门.001", "隔扇门"], "腐朽", "一般", "2026-03-21", "门扇下槛近地部位受潮腐朽，局部榫卯松动。"),
            (["槛窗.1/1#2/1", "槛窗"], "开裂", "轻微", "2026-03-22", "槛窗边框出现轻微开裂，尚未影响开合。"),
            (["翼角椽"], "变形", "一般", "2026-03-22", "翼角椽端部略有翘曲变形，建议进行校正。"),
            (["墙体.001", "墙体"], "渗水", "一般", "2026-03-23", "墙体表面存在雨水渗痕，需检查排水与防水层。"),
            (["望板"], "脱落", "严重", "2026-03-23", "望板局部饰面起鼓脱落，存在继续剥离风险。"),
        ]

        disease_records = []
        for keywords, dtype, severity, check_date, detail in disease_specs:
            component = self._pick_component(used_ids, keywords)
            if not component:
                continue
            disease_records.append(
                Disease(
                    component=component,
                    type=dtype,
                    severity=severity,
                    check_date=check_date,
                    detail=detail,
                )
            )
        Disease.objects.bulk_create(disease_records, batch_size=100)

        disease_map = {
            (d.component.name, d.type, str(d.check_date)): d
            for d in Disease.objects.select_related("component").all()
        }

        repair_specs = [
            (["台明"], "填补", "2026-03-25", "采用与原构造相容的修补材料对台明风化部位进行局部填补和表面防护。"),
            (["踏跺"], "加固", "2026-03-26", "对踏跺裂缝进行清缝灌浆，并在交接部位做柔性加固。"),
            (["柱子.0/0", "柱子"], "加固", "2026-03-27", "对柱身裂缝实施环箍加固与含水率控制，保留原构件。"),
            (["额枋.0/0#0/1", "额枋"], "加固", "2026-03-28", "对额枋下挠部位进行临时支顶与结构复核，后续实施隐蔽加固。"),
            (["补间斗栱.001", "补间斗栱"], "防腐处理", "2026-03-29", "清除糟朽部分后进行防腐处理，并补绘缺失彩画层。"),
            (["隔扇门.001", "隔扇门"], "替换", "2026-03-30", "更换门扇下部腐朽木件，榫卯按原制做法复原。"),
            (["墙体.001", "墙体"], "防水处理", "2026-03-31", "对墙体渗水区域实施排水梳理和防水修补，减轻返潮问题。"),
            (["望板"], "彩绘修复", "2026-04-01", "对望板脱落饰面进行加固回贴，并修复局部彩绘层。"),
        ]

        operator = None
        try:
            from apps.user.models import User

            operator = User.objects.filter(username="admin").first() or User.objects.order_by("id").first()
        except Exception:
            operator = None

        repair_records = []
        used_for_repair: set[int] = set()
        for keywords, method, date, remark in repair_specs:
            component = self._pick_component(used_for_repair, keywords)
            if not component:
                continue
            linked_disease = None
            for disease in disease_records:
                if disease.component.name == component.name:
                    linked_disease = disease_map.get((component.name, disease.type, str(disease.check_date)))
                    break
            repair_records.append(
                Repair(
                    component=component,
                    disease=linked_disease,
                    method=method,
                    operator=operator,
                    date=date,
                    remark=remark,
                )
            )
        Repair.objects.bulk_create(repair_records, batch_size=100)
        return len(disease_records), len(repair_records)

    def _truncate_all(self) -> tuple[int, int, int, int]:
        repair_count = Repair.objects.count()
        disease_count = Disease.objects.count()
        component_count = Component.objects.count()
        building_count = Building.objects.count()

        with connection.cursor() as cursor:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
            cursor.execute("TRUNCATE TABLE repair;")
            cursor.execute("TRUNCATE TABLE disease;")
            cursor.execute("TRUNCATE TABLE component;")
            cursor.execute("TRUNCATE TABLE building;")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

        return building_count, component_count, disease_count, repair_count

    @transaction.atomic
    def handle(self, *args, **options):
        glb_path = Path(options["glb_path"]).expanduser().resolve()
        if not glb_path.exists():
            raise CommandError(f"GLB 文件不存在: {glb_path}")

        try:
            gltf = read_glb_json(glb_path)
        except Exception as exc:
            raise CommandError(str(exc)) from exc

        component_rows = collect_component_rows(gltf, options["model_url"], options["code_prefix"])
        if not component_rows:
            raise CommandError("未从 GLB 中提取到任何构件名称")

        if options["purge_existing"]:
            building_count, component_count, disease_count, repair_count = self._truncate_all()
            self.stdout.write(
                self.style.WARNING(
                    f"已清空旧数据：building={building_count}, component={component_count}, disease={disease_count}, repair={repair_count}"
                )
            )

        building = Building.objects.create(
            name=options["building_name"],
            era=options["building_era"],
            type=options["building_type"],
            address=options["building_address"],
            description=(
                f"由 GLB 模型自动同步生成。源文件：{glb_path.name}；"
                f"共导入 {len(component_rows)} 个唯一构件名称，用于与三维模型匹配。"
            ),
        )

        components = [
            Component(
                building=building,
                code=row["code"],
                name=row["name"],
                type=row["type"],
                material=row["material"],
                size_info=row["size_info"],
                coord_xyz=row["coord_xyz"],
                model_path=row["model_path"],
            )
            for row in component_rows
        ]
        Component.objects.bulk_create(components, batch_size=500)

        disease_count = 0
        repair_count = 0
        if options["seed_records"]:
            disease_count, repair_count = self._seed_disease_and_repair()

        if options["write_fixtures"]:
            base_dir = Path(__file__).resolve().parents[4]
            building_fixture_path = base_dir / "apps" / "building" / "fixtures" / "buildings.json"
            component_fixture_path = base_dir / "apps" / "component" / "fixtures" / "components.json"

            building_fixture = [
                {
                    "model": "building.building",
                    "pk": 1,
                    "fields": {
                        "name": building.name,
                        "era": building.era,
                        "type": building.type,
                        "address": building.address,
                        "description": building.description,
                    },
                }
            ]
            component_fixture = []
            for pk, row in enumerate(component_rows, start=1):
                component_fixture.append(
                    {
                        "model": "component.component",
                        "pk": pk,
                        "fields": {
                            "building": 1,
                            "code": row["code"],
                            "name": row["name"],
                            "type": row["type"],
                            "material": row["material"],
                            "size_info": row["size_info"],
                            "coord_xyz": row["coord_xyz"] or None,
                            "model_path": row["model_path"],
                        },
                    }
                )

            building_fixture_path.write_text(json.dumps(building_fixture, ensure_ascii=False, indent=2), encoding="utf-8")
            component_fixture_path.write_text(json.dumps(component_fixture, ensure_ascii=False, indent=2), encoding="utf-8")
            self.stdout.write(self.style.SUCCESS("已覆盖 fixtures/buildings.json 与 fixtures/components.json"))

        self.stdout.write(
            self.style.SUCCESS(
                f"导入完成：building=1, component={len(component_rows)}, disease={disease_count}, repair={repair_count}"
            )
        )
        preview = "，".join(row["name"] for row in component_rows[:10])
        self.stdout.write(f"前 10 个构件：{preview}")
