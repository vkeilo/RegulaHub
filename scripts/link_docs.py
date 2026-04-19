#!/usr/bin/env python3
"""
link_docs.py - 基于 file_index.json 在 docs 分类目录下创建/更新软链接

用法:
    python3 link_docs.py [--dry-run]

参数:
    --dry-run    仅预览操作，不实际创建链接

逻辑:
    1. 读取 dbs/file_index.json 和 dbs/file_class.json
    2. 遍历每个文件，根据 category 在 docs/{序号}-{类别名}/ 下创建软链接
    3. 软链接使用相对路径指向 collected/ 目录下的实际文件
    4. 若类别 "0" 的文件数 > 5，执行前需二次确认
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List


# ── 路径常量 ──────────────────────────────────────────────
REPO_DIR = Path(__file__).resolve().parent.parent
COLLECTED_DIR = REPO_DIR / "collected"
DOCS_DIR = REPO_DIR / "docs"
DBS_DIR = REPO_DIR / "docs"

FILE_INDEX_PATH = REPO_DIR / "dbs" / "file_index.json"
FILE_CLASS_PATH = REPO_DIR / "dbs" / "file_class.json"


def load_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_category_dir_name(class_id: str, class_map: Dict[str, str]) -> str:
    """根据类别 ID 返回目录名，如 '01-Laws-and-Regulations'"""
    name = class_map.get(class_id, "Unknow")
    return f"{int(class_id):02d}-{name}"


def compute_relative_target(source: Path, target: Path) -> str:
    """
    计算 source 指向 target 的相对路径字符串
    source: 软链接所在的路径 (docs/XX-Category/file.pdf)
    target: 实际文件的路径 (collected/file.pdf)
    """
    return os.path.relpath(target, source.parent)


def main() -> int:
    parser = argparse.ArgumentParser(description="基于 file_index.json 创建分类软链接")
    parser.add_argument("--dry-run", action="store_true", help="仅预览，不实际执行")
    args = parser.parse_args()

    # 加载数据
    index_data = load_json(FILE_INDEX_PATH)
    class_data = load_json(FILE_CLASS_PATH)
    class_map: Dict[str, str] = class_data["file_class"]
    files: List[dict] = index_data["files"]

    # 统计类别 "0" 的数量
    cat0_count = sum(1 for f in files if "0" in f.get("category", []))

    # 二次确认
    if cat0_count > 5:
        print(f"⚠️  警告: 有 {cat0_count} 个文件类别为 '0' (Unknow)，可能需要人工检查。")
        print("   以下为类别 '0' 的文件:")
        for f in files:
            if "0" in f.get("category", []):
                print(f"     - {f['object_name']}")

        try:
            confirm = input("\n   是否继续？(y/N): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n已取消。")
            return 1

        if confirm != "y":
            print("已取消。")
            return 1
        print()

    # 执行链接创建
    created = 0
    updated = 0
    skipped = 0
    failed = 0

    print(f"{'[预览] ' if args.dry_run else ''}开始处理 {len(files)} 个文件...\n")

    for file_info in files:
        obj_name = file_info["object_name"]
        categories = file_info.get("category", ["0"])

        source_file = COLLECTED_DIR / obj_name
        if not source_file.exists():
            print(f"  ❌ 源文件不存在: {obj_name}")
            failed += 1
            continue

        for cat_id in categories:
            dir_name = get_category_dir_name(cat_id, class_map)
            cat_dir = DOCS_DIR / dir_name
            link_path = cat_dir / obj_name

            # 确保分类目录存在
            if not args.dry_run:
                cat_dir.mkdir(parents=True, exist_ok=True)

            # 计算相对路径
            rel_target = compute_relative_target(link_path, source_file)

            # 判断当前状态
            if link_path.exists() or link_path.is_symlink():
                # 检查是否已指向正确目标
                if link_path.is_symlink():
                    existing_target = os.readlink(str(link_path))
                    if existing_target == rel_target:
                        print(f"  ⏭  已存在，跳过: {dir_name}/{obj_name}")
                        skipped += 1
                        continue
                    else:
                        # 链接目标已变化，需要更新
                        print(f"  🔄 更新链接: {dir_name}/{obj_name}")
                        print(f"       旧: {existing_target}")
                        print(f"       新: {rel_target}")
                        if not args.dry_run:
                            link_path.unlink()
                            link_path.symlink_to(rel_target)
                        updated += 1
                        continue
                else:
                    # 存在同名实体文件，不覆盖
                    print(f"  ⚠️  同名文件已存在（非链接），跳过: {dir_name}/{obj_name}")
                    skipped += 1
                    continue

            # 创建新链接
            print(f"  ✅ 创建链接: {dir_name}/{obj_name}")
            print(f"       → {rel_target}")
            if not args.dry_run:
                link_path.symlink_to(rel_target)
            created += 1

    # 汇总
    print(f"\n{'[预览] ' if args.dry_run else ''}========== 完成 ==========")
    print(f"  创建: {created}")
    print(f"  更新: {updated}")
    print(f"  跳过: {skipped}")
    if failed:
        print(f"  失败: {failed}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
