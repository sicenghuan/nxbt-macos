#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最小化安装脚本
"""

import sys
import subprocess
import importlib
import os

def check_python_version():
    """检查 Python 版本"""
    print(f"Python 版本: {sys.version}")
    
    if sys.version_info < (3, 9):
        print("❌ 需要 Python 3.9 或更高版本")
        return False
    
    return True

def install_dependencies():
    """安装依赖"""
    print("\n📦 安装依赖...")
    
    # 基础依赖
    base_deps = [
        "pyobjc==9.2.1",  # 兼容 Python 3.9 的版本
        "pyobjc-framework-CoreBluetooth==9.2.1",
        "pyobjc-framework-IOBluetooth==9.2.1",
        "pyobjc-framework-Foundation==9.2.1",
        "aiofiles>=23.0",
        "click>=8.0",
    ]
    
    try:
        for dep in base_deps:
            print(f"安装: {dep}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
        
        print("✅ 依赖安装完成")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖安装失败: {e}")
        return False

def test_imports():
    """测试导入"""
    print("\n🧪 测试导入...")
    
    test_modules = [
        ("objc", "PyObjC"),
        ("CoreBluetooth", "CoreBluetooth 框架"),
        ("Foundation", "Foundation 框架"),
    ]
    
    all_ok = True
    for module_name, display_name in test_modules:
        try:
            importlib.import_module(module_name)
            print(f"✅ {display_name} 导入成功")
        except ImportError as e:
            print(f"❌ {display_name} 导入失败: {e}")
            all_ok = False
    
    return all_ok

def create_config_dir():
    """创建配置目录"""
    print("\n📁 创建配置目录...")
    
    config_dir = os.path.expanduser("~/.nxbt_macos")
    os.makedirs(config_dir, exist_ok=True)
    
    print(f"配置目录: {config_dir}")
    return config_dir

def main():
    """主函数"""
    print("🚀 NXBT for macOS 最小化安装")
    
    # 检查 Python 版本
    if not check_python_version():
        return 1
    
    # 安装依赖
    if not install_dependencies():
        return 1
    
    # 测试导入
    if not test_imports():
        return 1
    
    # 创建配置目录
    create_config_dir()
    
    # 安装本地包
    print("\n🔧 安装本地包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-e", "."])
        print("✅ 本地包安装成功")
    except subprocess.CalledProcessError as e:
        print(f"❌ 本地包安装失败: {e}")
        return 1
    
    # 最终测试
    print("\n🎯 最终测试...")
    try:
        import nxbt_macos
        print("✅ nxbt_macos 模块导入成功")
        
        # 测试命令行工具
        from nxbt_macos.cli import main as cli_main
        print("✅ 命令行工具加载成功")
        
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return 1
    
    print("\n🎉 安装完成!")
    print("\n📋 使用说明:")
    print("  nxbt-macos --help")
    print("  nxbt-macos start")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())