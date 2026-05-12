#!/bin/bash
# NXBT for macOS 自动安装脚本（无交互）

set -e

echo "🚀 开始自动安装 NXBT for macOS..."
echo ""

# 检查 Python 版本
echo "🔍 检查 Python 版本..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python 版本: $python_version"

# 自动创建虚拟环境
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  不在虚拟环境中，自动创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    echo "虚拟环境已激活"
fi

# 安装依赖
echo ""
echo "📦 安装依赖..."
pip3 install --upgrade pip
pip3 install -e .

# 检查 PyObjC 安装
echo ""
echo "🔧 检查 PyObjC 安装..."
python3 -c "
try:
    import objc
    import CoreBluetooth
    import Foundation
    print('✅ PyObjC 安装正确')
except ImportError as e:
    print(f'❌ PyObjC 安装错误: {e}')
    print('正在安装 PyObjC...')
    import subprocess
    subprocess.run(['pip3', 'install', '--upgrade', '--force-reinstall', 'pyobjc'], check=True)
"

# 运行测试
echo ""
echo "🧪 运行基本测试..."
if python3 -c "import nxbt_macos; print('✅ 模块导入成功')" 2>/dev/null; then
    echo "✅ 模块导入测试通过"
else
    echo "❌ 模块导入测试失败"
    echo "尝试重新安装..."
    pip3 install -e . --force-reinstall
    if python3 -c "import nxbt_macos; print('✅ 模块导入成功')" 2>/dev/null; then
        echo "✅ 模块导入测试通过"
    else
        echo "❌ 模块导入测试失败"
        exit 1
    fi
fi

# 创建配置文件目录
echo ""
echo "📁 创建配置文件目录..."
mkdir -p ~/.nxbt_macos
echo "配置文件目录: ~/.nxbt_macos"

# 测试命令行工具
echo ""
echo "🔧 测试命令行工具..."
if command -v nxbt-macos &> /dev/null; then
    echo "✅ 命令行工具已安装"
    nxbt-macos --help
else
    echo "⚠️  命令行工具未找到，检查安装..."
    # 重新安装
    pip3 install -e . --force-reinstall
fi

# 显示安装完成信息
echo ""
echo "🎉 自动安装完成!"
echo ""
echo "📋 使用说明:"
echo "  虚拟环境已激活，使用以下命令:"
echo "  source venv/bin/activate"
echo "  nxbt-macos --help"
echo ""
echo "💡 提示: 要退出虚拟环境，运行: deactivate"

exit 0