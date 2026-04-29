#!/bin/bash
# 脱敏打包脚本 - 用于上传到GitHub
# 使用方式: bash pack_for_github.sh

set -e

PACKAGE_NAME="ai-doc-generator-source"
OUTPUT_DIR="./dist"

echo "=== AI Doc Generator 脱敏打包 ==="
echo ""

# 清理旧文件
rm -rf "$OUTPUT_DIR"
mkdir -p "$OUTPUT_DIR"

# 创建临时目录
TEMP_DIR=$(mktemp -d)
echo "临时目录: $TEMP_DIR"

# 使用 git archive 排除 .gitignore 中的文件创建干净副本
git archive --prefix="$PACKAGE_NAME/" HEAD | tar -x -C "$TEMP_DIR"

# 清理 .gitkeep 等不需要的文件
rm -f "$TEMP_DIR/$PACKAGE_NAME/.env" 2>/dev/null || true

# 使用 Python 创建 zip 压缩包
cd "$TEMP_DIR"
python3 -c "
import zipfile
import os

pkg_name = '$PACKAGE_NAME'
output_dir = '$OUTPUT_DIR'
os.makedirs(output_dir, exist_ok=True)

zip_path = os.path.join(output_dir, pkg_name + '.zip')
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(pkg_name):
        # 排除特定目录
        dirs[:] = [d for d in dirs if d not in ['__pycache__', '.pytest_cache', 'node_modules', '.git']]
        for file in files:
            if file.endswith('.pyc'):
                continue
            file_path = os.path.join(root, file)
            arcname = file_path
            zf.write(file_path, arcname)
print(f'Created: {zip_path}')
"
cd - > /dev/null

# 清理临时目录
rm -rf "$TEMP_DIR"

echo ""
echo "打包完成: $OUTPUT_DIR/${PACKAGE_NAME}.zip"
echo ""

# 显示压缩包内容统计
echo "=== 包内容统计 ==="
python3 -c "
import zipfile
import os
zip_path = '$OUTPUT_DIR/${PACKAGE_NAME}.zip'
with zipfile.ZipFile(zip_path, 'r') as zf:
    total_size = sum(info.file_size for info in zf.infolist())
    file_count = len(zf.infolist())
    print(f'文件数量: {file_count}')
    print(f'压缩前大小: {total_size / 1024 / 1024:.2f} MB')
    print(f'压缩后大小: {os.path.getsize(zip_path) / 1024 / 1024:.2f} MB')
"

echo ""
echo "=== 注意事项 ==="
echo "1. .env 文件已被排除（包含真实API密钥）"
echo "2. node_modules 已排除（用户需自行 npm install）"
echo "3. data/ 和 output/ 目录已排除（运行时生成）"
echo "4. 上传前请先检查 config/.env.example 中的占位符是否正确"
