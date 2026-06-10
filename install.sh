#!/bin/bash
set -e

echo "🧹 Claude iOS Reset - 安装脚本"
echo "================================"

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未检测到 Python3，请先安装 Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ 检测到 Python $PYTHON_VERSION"

# 创建临时目录
TEMP_DIR=$(mktemp -d)
cd "$TEMP_DIR"

# 下载最新代码
echo "📥 下载 claude-ios-reset..."
git clone https://github.com/YOUR_USERNAME/claude-ios-reset.git 2>/dev/null || {
    echo "⚠️  无法从 GitHub 下载，使用本地安装..."
    cp -r "$PWD" "$TEMP_DIR/claude-ios-reset"
}

cd claude-ios-reset

# 安装
echo "🔧 安装中..."
pip3 install -e . --user

# 清理
cd ..
rm -rf "$TEMP_DIR"

echo ""
echo "✅ 安装完成！"
echo ""
echo "使用方法:"
echo "  claude-ios-reset    # 启动交互式指导"
echo ""
echo "或导入为 AI Skill:"
echo "  cp skills/claude-ios-reset.md ~/.claude/skills/"
