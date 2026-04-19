#!/usr/bin/env python3
"""
generate_file_index.py - 从 collected 目录生成文件索引 JSON

用法:
    python3 generate_file_index.py [--collected-dir <path>] [--output <path>]

默认:
    collected-dir: ../collected (相对于脚本所在目录)
    output: ../dbs/file_index.json
"""

import os
import json
import re
import argparse
from pathlib import Path
from typing import Optional, Dict, Any, List


def parse_filename(filename: str) -> Optional[Dict[str, Any]]:
    """
    解析文件名，提取各个元素
    
    文件名格式: {国家}_{名称}_{简称}_{YYYY-MM}_{md5}.pdf
    
    返回:
        {
            'object_name': 完整文件名,
            'region': 地区/国家代码,
            'name': 文件名,
            'abbr': 文件名缩写,
            'date': 发布年月,
            'md5': MD5前10位
            'category': 类别列表，默认0类
        }
    """
    # 去掉 .pdf 后缀
    if not filename.endswith('.pdf'):
        return None
    
    name = filename[:-4]
    
    # 解析格式: {国家}_{名称}_{简称}_{YYYY-MM}_{md5}
    # 使用正则匹配
    pattern = r'^([A-Z]+)_([A-Za-z0-9-]+)_([A-Za-z0-9-]+)_(\d{4}-\d{2})_([a-f0-9]{10})$'
    match = re.match(pattern, name)
    
    if not match:
        print(f"警告: 无法解析文件名格式: {filename}")
        return None
    
    return {
        'object_name': filename,
        'region': match.group(1),
        'name': match.group(2),
        'abbr': match.group(3),
        'date': match.group(4),
        'md5': match.group(5),
        'category': ['0']
    }


def generate_index(collected_dir: Path, output_path: Path) -> Dict[str, List[Dict[str, Any]]]:
    """
    扫描 collected 目录并生成索引
    
    返回:
        {'files': [...已解析的文件列表...]}
    """
    files_list = []
    
    # 扫描目录
    pdf_files = sorted(collected_dir.glob('*.pdf'))
    
    for pdf_file in pdf_files:
        parsed = parse_filename(pdf_file.name)
        if parsed:
            files_list.append(parsed)
    
    result = {'files': files_list}
    
    # 确保 dbs 目录存在
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 写入 JSON
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description='从 collected 目录生成文件索引 JSON'
    )
    parser.add_argument(
        '--collected-dir',
        type=str,
        default=None,
        help='collected 目录路径 (默认: ../collected)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='输出 JSON 文件路径 (默认: ../dbs/file_index.json)'
    )
    
    args = parser.parse_args()
    
    # 获取脚本所在目录
    script_dir = Path(__file__).parent.resolve()
    
    # 设置默认路径
    collected_dir = Path(args.collected_dir) if args.collected_dir else script_dir / '../collected'
    output_path = Path(args.output) if args.output else script_dir / '../dbs/file_index.json'
    
    # 解析相对路径
    collected_dir = collected_dir.resolve()
    output_path = output_path.resolve()
    
    print(f"扫描目录: {collected_dir}")
    print(f"输出文件: {output_path}")
    print()
    
    if not collected_dir.exists():
        print(f"错误: collected 目录不存在: {collected_dir}")
        return 1
    
    result = generate_index(collected_dir, output_path)
    
    print(f"成功生成索引:")
    print(f"  - 文件数: {len(result['files'])}")
    print(f"  - 输出: {output_path}")
    
    return 0


if __name__ == '__main__':
    exit(main())
