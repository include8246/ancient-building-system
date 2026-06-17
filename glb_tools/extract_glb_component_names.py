import argparse
import csv
import json
import re
import struct
from collections import Counter
from pathlib import Path


def read_glb_json(glb_path: Path) -> dict:
    with glb_path.open("rb") as f:
        magic, version, _length = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise ValueError(f"不是有效的 GLB 文件: {glb_path}")
        if version != 2:
            raise ValueError(f"暂只支持 glTF 2.0，当前版本: {version}")

        chunk_length, chunk_type = struct.unpack("<I4s", f.read(8))
        if chunk_type != b"JSON":
            raise ValueError("GLB 第一个数据块不是 JSON")

        return json.loads(f.read(chunk_length).decode("utf-8"))


def normalize_component_name(name: str) -> str:
    text = name.strip()
    text = re.sub(r"\.\d+/\d+#\d+/\d+$", "", text)
    text = re.sub(r"#\d+/\d+$", "", text)
    text = re.sub(r"/\d+$", "", text)
    text = re.sub(r"\.\d+$", "", text)
    return text.strip()


def extract_names(gltf: dict, key: str) -> list[str]:
    items = gltf.get(key, [])
    return [item.get("name", "").strip() for item in items if isinstance(item, dict) and item.get("name")]


def write_txt(path: Path, title: str, rows: list[str]) -> None:
    path.write_text(title + "\n" + "\n".join(rows) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        rows = [{"name": "", "normalized_name": "", "count": 0, "source": ""}]

    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_report(glb_path: Path, output_dir: Path) -> dict:
    gltf = read_glb_json(glb_path)
    node_names = extract_names(gltf, "nodes")
    mesh_names = extract_names(gltf, "meshes")
    material_names = extract_names(gltf, "materials")

    all_component_names = node_names + mesh_names
    normalized_counter = Counter(normalize_component_name(name) for name in all_component_names if name)
    raw_counter = Counter(all_component_names)

    unique_raw_names = sorted(raw_counter)
    unique_normalized_names = sorted(normalized_counter)

    output_dir.mkdir(parents=True, exist_ok=True)

    summary = {
        "glb_file": str(glb_path),
        "node_name_count": len(node_names),
        "mesh_name_count": len(mesh_names),
        "material_name_count": len(material_names),
        "unique_raw_component_name_count": len(unique_raw_names),
        "unique_normalized_component_name_count": len(unique_normalized_names),
        "normalized_component_names": [
            {"name": name, "count": normalized_counter[name]} for name in unique_normalized_names
        ],
        "raw_component_names": [
            {"name": name, "normalized_name": normalize_component_name(name), "count": raw_counter[name]}
            for name in unique_raw_names
        ],
        "material_names": material_names,
    }

    base_name = glb_path.stem
    write_txt(
        output_dir / f"{base_name}_构件名称清单.txt",
        f"{base_name} 构件名称（归一化去重）",
        [f"{item['name']}（{item['count']}）" for item in summary["normalized_component_names"]],
    )
    write_csv(
        output_dir / f"{base_name}_构件名称明细.csv",
        [
            {
                "name": item["name"],
                "normalized_name": item["normalized_name"],
                "count": item["count"],
                "source": "node_or_mesh",
            }
            for item in summary["raw_component_names"]
        ],
    )
    (output_dir / f"{base_name}_提取结果.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="提取 GLB 模型中的构件名称")
    parser.add_argument("glb_path", help="GLB 文件路径")
    parser.add_argument(
        "-o",
        "--output-dir",
        default=".",
        help="输出目录，默认当前目录",
    )
    args = parser.parse_args()

    glb_path = Path(args.glb_path).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()

    summary = build_report(glb_path, output_dir)
    print(f"已处理: {glb_path.name}")
    print(f"节点名称数: {summary['node_name_count']}")
    print(f"网格名称数: {summary['mesh_name_count']}")
    print(f"材质名称数: {summary['material_name_count']}")
    print(f"原始构件名去重后: {summary['unique_raw_component_name_count']}")
    print(f"归一化构件名去重后: {summary['unique_normalized_component_name_count']}")
    print(f"输出目录: {output_dir}")


if __name__ == "__main__":
    main()
