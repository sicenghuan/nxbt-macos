#!/bin/bash
# NXBT for macOS 安装脚本

set -e

echo "🚀 开始安装 NXBT for macOS..."
echo ""

# 检查 Python 版本
echo "🔍 检查 Python 版本..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python 版本: $python_version"

# 检查是否在虚拟环境中
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  不在虚拟环境中，建议使用虚拟环境"
    read -p "是否创建虚拟环境? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "创建虚拟环境..."
        python3 -m venv venv
        source venv/bin/activate
        echo "虚拟环境已激活"
    fi
fi

# 安装依赖
echo ""
echo "📦 安装依赖..."
pip install --upgrade pip
pip install -e .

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
    print('请尝试: pip install --upgrade --force-reinstall pyobjc')
"

# 运行测试
echo ""
echo "🧪 运行基本测试..."
if python3 -c "import nxbt_macos; print('✅ 模块导入成功')" 2>/dev/null; then
    echo "✅ 模块导入测试通过"
else
    echo "❌ 模块导入测试失败"
    exit 1
fi

# 创建配置文件目录
echo ""
echo "📁 创建配置文件目录..."
mkdir -p ~/.nxbt_macos
echo "配置文件目录: ~/.nxbt_macos"

# 显示使用说明
echo ""
echo "🎉 安装完成!"
echo ""
echo "📋 使用说明:"
echo "  1. 启动控制器: nxbt-macos start"
echo "  2. 按下按钮: nxbt-macos press A"
echo "  3. 倾斜摇杆: nxbt-macos stick left --x 100 --y 0"
echo "  4. 查看帮助: nxbt-macos --help"
echo ""
echo "💡 提示:"
echo "  • 确保 Switch 在控制器配对页面"
echo "  • macOS 需要蓝牙权限"
echo "  • 首次连接可能需要授权"
echo ""
echo "🔧 故障排除:"
echo "  • 检查蓝牙是否开启: system_profiler SPBluetoothDataType"
echo "  • 重置蓝牙: sudo pkill bluetoothd"
echo "  • 查看日志: nxbt-macos start --verbose"

exit 0