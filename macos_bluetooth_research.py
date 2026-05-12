#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
macOS Bluetooth API 研究脚本
探索 macOS 上的蓝牙功能，为 NXBT 移植做准备
"""

import sys
import subprocess
import platform
import json
from typing import List, Dict, Optional

def check_system_info() -> Dict:
    """检查系统信息"""
    print("🔍 检查系统信息...")
    
    info = {
        "system": platform.system(),
        "version": platform.mac_ver()[0],
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
    }
    
    print(f"  系统: {info['system']} {info['version']}")
    print(f"  架构: {info['architecture']}")
    print(f"  Python: {info['python_version']}")
    
    return info

def check_bluetooth_status() -> bool:
    """检查蓝牙状态"""
    print("\n📡 检查蓝牙状态...")
    
    try:
        # 使用系统命令检查蓝牙状态
        result = subprocess.run(
            ["blueutil", "--power"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            status = result.stdout.strip()
            print(f"  蓝牙状态: {status}")
            return "1" in status or "on" in status.lower()
        else:
            print("  ⚠️ 未安装 blueutil，使用系统命令检查...")
            
            # 尝试使用系统偏好设置检查
            result = subprocess.run(
                ["system_profiler", "SPBluetoothDataType"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                if "Bluetooth Power: On" in result.stdout:
                    print("  蓝牙状态: 开启")
                    return True
                else:
                    print("  蓝牙状态: 关闭")
                    return False
    
    except FileNotFoundError:
        print("  ⚠️ blueutil 未安装")
    except subprocess.TimeoutExpired:
        print("  ⚠️ 检查蓝牙状态超时")
    except Exception as e:
        print(f"  ❌ 检查蓝牙状态失败: {e}")
    
    return False

def check_pyobjc_availability() -> bool:
    """检查 PyObjC 是否可用"""
    print("\n🐍 检查 PyObjC 可用性...")
    
    try:
        import objc
        import Foundation
        import IOBluetooth
        
        print("  ✅ PyObjC 可用")
        print(f"    objc 版本: {objc.__version__}")
        
        # 测试导入 CoreBluetooth
        try:
            import CoreBluetooth
            print("  ✅ CoreBluetooth 可用")
        except ImportError:
            print("  ⚠️ CoreBluetooth 不可用")
            
        return True
        
    except ImportError as e:
        print(f"  ❌ PyObjC 不可用: {e}")
        return False

def list_bluetooth_devices() -> List[Dict]:
    """列出可用的蓝牙设备"""
    print("\n📱 列出蓝牙设备...")
    
    devices = []
    
    try:
        # 使用系统命令列出蓝牙设备
        result = subprocess.run(
            ["system_profiler", "SPBluetoothDataType", "-json"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            data = json.loads(result.stdout)
            
            # 解析蓝牙设备信息
            bluetooth_data = data.get("SPBluetoothDataType", [])
            if bluetooth_data:
                controllers = bluetooth_data[0].get("controller_properties", {})
                if controllers:
                    print(f"  蓝牙控制器: {controllers.get('controller_state', '未知')}")
                    
                # 获取配对设备
                devices_data = bluetooth_data[0].get("device_connected", [])
                for device in devices_data:
                    device_info = {
                        "name": device.get("device_name", "未知"),
                        "address": device.get("device_addr", "未知"),
                        "connected": device.get("device_connected", False),
                        "type": device.get("device_services", "未知")
                    }
                    devices.append(device_info)
                    print(f"  设备: {device_info['name']} ({device_info['address']})")
        
    except json.JSONDecodeError:
        print("  ⚠️ JSON 解析失败")
    except Exception as e:
        print(f"  ❌ 列出设备失败: {e}")
    
    return devices

def check_hid_capabilities() -> None:
    """检查 HID 设备模拟能力"""
    print("\n🎮 检查 HID 设备模拟能力...")
    
    try:
        # 检查 IOKit 相关框架
        import CoreFoundation
        import IOKit
        
        print("  ✅ CoreFoundation 可用")
        print("  ✅ IOKit 可用")
        
        # 尝试创建简单的 HID 设备描述
        from IOKit import hid
        
        print("  ✅ IOHIDManager 可用")
        
        # 创建 HID 管理器
        manager = hid.IOHIDManagerCreate(None, None)
        print(f"  HID 管理器创建成功: {manager}")
        
    except ImportError as e:
        print(f"  ⚠️ HID 相关模块不可用: {e}")
    except Exception as e:
        print(f"  ❌ 检查 HID 能力失败: {e}")

def test_bluetooth_apis() -> None:
    """测试蓝牙相关 API"""
    print("\n🧪 测试蓝牙 API...")
    
    try:
        import IOBluetooth
        
        # 获取本地设备地址
        device = IOBluetooth.IOBluetoothHostController.defaultController()
        if device:
            address = device.addressAsString()
            print(f"  ✅ 本机蓝牙地址: {address}")
            print(f"  ✅ 蓝牙名称: {device.nameAsString()}")
            print(f"  ✅ 蓝牙状态: {'开启' if device.powerState() else '关闭'}")
        else:
            print("  ❌ 无法获取蓝牙控制器")
            
    except ImportError as e:
        print(f"  ❌ IOBluetooth 不可用: {e}")
    except Exception as e:
        print(f"  ❌ 测试蓝牙 API 失败: {e}")

def check_security_permissions() -> None:
    """检查安全权限"""
    print("\n🔐 检查安全权限...")
    
    # 检查蓝牙权限
    try:
        # 在 macOS 10.15+ 需要蓝牙权限
        result = subprocess.run(
            ["tccutil", "reset", "Service", "kTCCServiceBluetooth"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("  ⚠️ 蓝牙权限可能需要用户授权")
        else:
            print("  ℹ️  tccutil 命令不可用")
            
    except Exception as e:
        print(f"  ⚠️ 检查权限失败: {e}")
    
    # 检查辅助功能权限（对于模拟输入）
    print("  ℹ️  模拟输入可能需要辅助功能权限")

def main():
    """主函数"""
    print("=" * 60)
    print("macOS Bluetooth API 研究")
    print("=" * 60)
    
    # 检查系统信息
    system_info = check_system_info()
    
    if system_info["system"] != "Darwin":
        print("❌ 此脚本只能在 macOS 上运行")
        return
    
    # 检查蓝牙状态
    bluetooth_enabled = check_bluetooth_status()
    if not bluetooth_enabled:
        print("⚠️  蓝牙未开启，部分功能可能无法使用")
    
    # 检查 PyObjC
    pyobjc_available = check_pyobjc_availability()
    if not pyobjc_available:
        print("❌ PyObjC 是必需的，请安装: pip install pyobjc")
        return
    
    # 列出蓝牙设备
    devices = list_bluetooth_devices()
    
    # 检查 HID 能力
    check_hid_capabilities()
    
    # 测试蓝牙 API
    test_bluetooth_apis()
    
    # 检查安全权限
    check_security_permissions()
    
    print("\n" + "=" * 60)
    print("研究完成")
    print("=" * 60)
    
    # 总结
    print("\n📊 总结:")
    print(f"  ✅ 系统: macOS {system_info['version']}")
    print(f"  ✅ 蓝牙: {'开启' if bluetooth_enabled else '关闭'}")
    print(f"  ✅ PyObjC: {'可用' if pyobjc_available else '不可用'}")
    print(f"  ✅ 发现设备数: {len(devices)}")
    
    print("\n🎯 下一步:")
    print("  1. 研究 macOS HID 设备模拟 API")
    print("  2. 分析 Switch 蓝牙协议")
    print("  3. 创建 macOS 蓝牙适配层")

if __name__ == "__main__":
    main()