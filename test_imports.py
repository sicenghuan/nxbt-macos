#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的导入测试
验证 PyObjC 和 macOS 框架是否可用
"""

print("🔧 测试 macOS 框架导入...")

# 1. 测试 objc 基础
try:
    import objc
    print(f"✅ objc 版本: {objc.__version__}")
except ImportError as e:
    print(f"❌ objc 导入失败: {e}")
    exit(1)

# 2. 测试 Foundation
try:
    import Foundation
    print("✅ Foundation 可用")
except ImportError as e:
    print(f"❌ Foundation 导入失败: {e}")

# 3. 测试 IOBluetooth
try:
    import IOBluetooth
    print("✅ IOBluetooth 可用")
    
    # 测试基本功能
    host_controller = IOBluetooth.IOBluetoothHostController.defaultController()
    if host_controller:
        address = host_controller.addressAsString()
        print(f"   本机蓝牙地址: {address}")
    else:
        print("   ⚠️ 无法获取蓝牙控制器")
        
except ImportError as e:
    print(f"❌ IOBluetooth 导入失败: {e}")

# 4. 测试 CoreBluetooth
try:
    import CoreBluetooth
    print("✅ CoreBluetooth 可用")
    
    # 测试中央管理器
    central_manager = CoreBluetooth.CBCentralManager.alloc().init()
    if central_manager:
        state = central_manager.state()
        print(f"   蓝牙状态: {state}")
    else:
        print("   ⚠️ 无法创建中央管理器")
        
except ImportError as e:
    print(f"❌ CoreBluetooth 导入失败: {e}")

# 5. 测试 IOKit
try:
    import IOKit
    print("✅ IOKit 可用")
except ImportError as e:
    print(f"❌ IOKit 导入失败: {e}")

# 6. 测试 CoreFoundation
try:
    import CoreFoundation
    print("✅ CoreFoundation 可用")
except ImportError as e:
    print(f"❌ CoreFoundation 导入失败: {e}")

print("\n🎯 导入测试完成！")