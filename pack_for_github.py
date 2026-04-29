#!/usr/bin/env python3
"""
AI Doc Generator 脱敏打包脚本
用于上传到GitHub前创建干净的源代码包
"""
import os
import zipfile
import shutil
import tempfile

PACKAGE_NAME = "ai-doc-generator-source"
OUTPUT_DIR = "./dist"

# 需要排除的目录/文件
EXCLUDE_DIRS = {
    '.git', '__pycache__', '.pytest_cache', 'node_modules',
    'data', 'output', 'chroma', '.venv', 'venv', 'dist', 'build',
    '.eggs', '.pytest_cache', '.mypy_cache', '.ruff_cache'
}

# 需要排除的文件
EXCLUDE_FILES = {
    '.env', '.env.local', '.env.production', '*.pyc', '*.pyo',
    '*.db', '.coverage', 'package-lock.json'  # 不排除 yarn.lock 或 pnpm-lock.yaml
}

def should_exclude(path):
    """检查路径是否应该被排除"""
    parts = path.split(os.sep)
    for part in parts:
        if part in EXCLUDE_DIRS:
            return True
        for pattern in EXCLUDE_FILES:
            if pattern.startswith('*') and part.endswith(pattern[1:]):
                return True
            elif part == pattern:
                return True
    return False

def create_package():
    """创建脱敏压缩包"""
    # 清理旧文件
    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    os.makedirs(OUTPUT_DIR)

    zip_path = os.path.join(OUTPUT_DIR, f"{PACKAGE_NAME}.zip")

    # 获取项目根目录
    repo_root = os.getcwd()

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(repo_root):
            # 修改 dirs原地删除需要排除的目录
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

            # 计算相对路径
            rel_root = os.path.relpath(root, repo_root)

            for file in files:
                file_path = os.path.join(root, file)

                # 检查文件是否应该排除
                if should_exclude(file):
                    continue

                # .env 文件特别处理 - 永远不包含
                if file == '.env':
                    print(f"  排除: {os.path.join(rel_root, file)} (包含敏感信息)")
                    continue

                # 添加到压缩包
                arcname = os.path.join(PACKAGE_NAME, rel_root, file) if rel_root != '.' else os.path.join(PACKAGE_NAME, file)
                zf.write(file_path, arcname)

    # 计算统计信息
    total_size = sum(info.file_size for info in zf.infolist())
    file_count = len(zf.infolist())

    return zip_path, file_count, total_size

if __name__ == "__main__":
    print("=== AI Doc Generator 脱敏打包 ===\n")

    zip_path, file_count, total_size = create_package()

    print(f"\n打包完成: {os.path.abspath(zip_path)}")
    print(f"\n=== 包内容统计 ===")
    print(f"文件数量: {file_count}")
    print(f"压缩前大小: {total_size / 1024 / 1024:.2f} MB")
    print(f"压缩后大小: {os.path.getsize(zip_path) / 1024 / 1024:.2f} MB")

    print("\n=== 已排除的内容 ===")
    print("1. .env 文件（包含真实API密钥）")
    print("2. node_modules/（用户需自行 npm install）")
    print("3. data/ 和 output/（运行时生成）")
    print("4. __pycache__/、.pytest_cache/ 等缓存目录")
    print("5. .git/ 版本控制目录")
