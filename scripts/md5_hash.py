#!/usr/bin/env python3
"""
md5_hash.py - 快速计算文件的 MD5 哈希值

用法:
    python3 md5_hash.py <文件路径>

示例:
    python3 md5_hash.py /path/to/file.txt
    python3 md5_hash.py ~/Downloads/archive.zip
"""

import hashlib
import sys
import os


def calc_md5(filepath: str, chunk_size: int = 8192) -> str:
    """计算文件的 MD5 哈希值（分块读取，支持大文件）"""
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(chunk_size):
            md5.update(chunk)
    return md5.hexdigest()


def main():
    if len(sys.argv) < 2:
        print("用法: python3 md5_hash.py <文件路径>")
        sys.exit(1)

    filepath = os.path.expanduser(sys.argv[1])

    if not os.path.exists(filepath):
        print(f"错误: 文件不存在 -> {filepath}")
        sys.exit(1)

    if not os.path.isfile(filepath):
        print(f"错误: 路径不是文件 -> {filepath}")
        sys.exit(1)

    file_size = os.path.getsize(filepath)
    md5_value = calc_md5(filepath)

    print(f"文件:  {os.path.abspath(filepath)}")
    print(f"大小:  {file_size:,} bytes")
    print(f"MD5:   {md5_value}")


if __name__ == "__main__":
    main()
