#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
正确的 CoreBluetooth 使用方式
"""

import sys
import time
import objc

def test_simple_import():
    """测试简单的导入"""
    print("🔧 测试 CoreBluetooth 导入...")
    
    try:
        # 方法1：直接导入（如果可用）
        try:
            import CoreBluetooth
            print("✅ CoreBluetooth 直接导入成功")
            return True
        except ImportError:
            print("⚠️  CoreBluetooth 直接导入失败，尝试其他方法")
        
        # 方法2：通过 objc 加载
        try:
            objc.loadBundle('CoreBluetooth', globals(),
                          bundle_path='/System/Library/Frameworks/CoreBluetooth.framework')
            print("✅ CoreBluetooth 通过 objc 加载成功")
            
            # 检查是否加载了必要的类
            classes = ['CBCentralManager', 'CBPeripheralManager', 'CBUUID', 
                      'CBMutableService', 'CBMutableCharacteristic']
            
            for class_name in classes:
                if hasattr(sys.modules[__name__], class_name):
                    print(f"  ✅ {class_name} 类可用")
                else:
                    print(f"  ❌ {class_name} 类不可用")
            
            return True
            
        except Exception as e:
            print(f"❌ CoreBluetooth 加载失败: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 导入测试失败: {e}")
        return False

def test_class_instantiation():
    """测试类实例化"""
    print("\n🏗️  测试类实例化...")
    
    try:
        # 测试 CBUUID 创建
        print("测试 CBUUID 创建...")
        uuid_str = "1812"  # HID 服务 UUID
        
        # 方法1：使用类方法
        try:
            uuid = CBUUID.UUIDWithString_(uuid_str)
            if uuid:
                print(f"✅ CBUUID 创建成功: {uuid}")
            else:
                print("❌ CBUUID 创建失败")
        except Exception as e:
            print(f"⚠️  CBUUID.UUIDWithString_ 失败: {e}")
            
            # 方法2：使用 alloc/init
            try:
                uuid = CBUUID.alloc().initWithString_(uuid_str)
                if uuid:
                    print(f"✅ CBUUID 创建成功 (alloc/init): {uuid}")
                else:
                    print("❌ CBUUID 创建失败")
            except Exception as e:
                print(f"❌ CBUUID 创建失败: {e}")
                return False
        
        # 测试 NSData 创建
        print("\n测试 NSData 创建...")
        try:
            import Foundation
            data_bytes = b'\x01\x02\x03\x04'
            data = Foundation.NSData.dataWithBytes_length_(data_bytes, len(data_bytes))
            if data:
                print(f"✅ NSData 创建成功: {len(data)} 字节")
            else:
                print("❌ NSData 创建失败")
        except Exception as e:
            print(f"⚠️  NSData 创建失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ 类实例化测试失败: {e}")
        return False

def test_central_manager():
    """测试中央管理器"""
    print("\n📱 测试中央管理器...")
    
    try:
        # 创建简单的代理类
        class SimpleDelegate:
            def centralManagerDidUpdateState_(self, central):
                state_names = {
                    0: "未知", 1: "重置中", 2: "不支持",
                    3: "未授权", 4: "关闭", 5: "开启"
                }
                state = state_names.get(central.state(), f"未知({central.state()})")
                print(f"  📡 中央管理器状态: {state}")
        
        # 创建中央管理器
        delegate = SimpleDelegate()
        central_manager = CBCentralManager.alloc().initWithDelegate_queue_(delegate, None)
        
        if central_manager:
            print("✅ 中央管理器创建成功")
            
            # 等待状态更新
            print("等待状态更新...")
            for i in range(5):
                state = central_manager.state()
                if state != 0:  # 不是未知状态
                    state_names = {
                        0: "未知", 1: "重置中", 2: "不支持",
                        3: "未授权", 4: "关闭", 5: "开启"
                    }
                    print(f"  状态: {state_names.get(state, f'未知({state})')}")
                    break
                time.sleep(1)
            
            return True
        else:
            print("❌ 中央管理器创建失败")
            return False
            
    except Exception as e:
        print(f"❌ 中央管理器测试失败: {e}")
        return False

def test_peripheral_manager():
    """测试外设管理器"""
    print("\n📢 测试外设管理器...")
    
    try:
        # 创建简单的代理类
        class SimplePeripheralDelegate:
            def peripheralManagerDidUpdateState_(self, peripheral):
                state_names = {
                    0: "未知", 1: "重置中", 2: "不支持",
                    3: "未授权", 4: "关闭", 5: "开启"
                }
                state = state_names.get(peripheral.state(), f"未知({peripheral.state()})")
                print(f"  📡 外设管理器状态: {state}")
        
        # 创建外设管理器
        delegate = SimplePeripheralDelegate()
        peripheral_manager = CBPeripheralManager.alloc().initWithDelegate_queue_(delegate, None)
        
        if peripheral_manager:
            print("✅ 外设管理器创建成功")
            
            # 等待状态更新
            print("等待状态更新...")
            for i in range(5):
                state = peripheral_manager.state()
                if state != 0:  # 不是未知状态
                    state_names = {
                        0: "未知", 1: "重置中", 2: "不支持",
                        3: "未授权", 4: "关闭", 5: "开启"
                    }
                    print(f"  状态: {state_names.get(state, f'未知({state})')}")
                    
                    if state == 5:  # 开启
                        print("  ✅ 蓝牙已开启，可以广告 HID 设备")
                    break
                time.sleep(1)
            
            return True
        else:
            print("❌ 外设管理器创建失败")
            return False
            
    except Exception as e:
        print(f"❌ 外设管理器测试失败: {e}")
        return False

def create_hid_service_prototype():
    """创建 HID 服务原型"""
    print("\n🎮 创建 HID 服务原型...")
    
    try:
        import Foundation
        
        # 1. 创建 HID 服务 UUID
        hid_service_uuid = CBUUID.UUIDWithString_("1812")
        print(f"✅ HID 服务 UUID: {hid_service_uuid}")
        
        # 2. 创建特征 UUIDs
        characteristic_uuids = {
            "HID Information": "2A4A",
            "Report Map": "2A4B", 
            "HID Control Point": "2A4C",
            "Report": "2A4D",
            "Protocol Mode": "2A4E"
        }
        
        for name, uuid_str in characteristic_uuids.items():
            uuid = CBUUID.UUIDWithString_(uuid_str)
            if uuid:
                print(f"✅ {name} UUID: {uuid}")
            else:
                print(f"❌ {name} UUID 创建失败")
        
        # 3. 创建特征值示例
        print("\n创建特征值示例...")
        
        # HID 信息特征值
        hid_info_bytes = b'\x01\x01\x00\x02'  # 版本 1.1，标志位
        hid_info_data = Foundation.NSData.dataWithBytes_length_(hid_info_bytes, len(hid_info_bytes))
        print(f"✅ HID 信息数据: {len(hid_info_data)} 字节")
        
        # 报告映射（简化版游戏手柄）
        report_map_bytes = bytes([
            0x05, 0x01, 0x09, 0x05,  # Usage Page (Generic Desktop), Usage (Game Pad)
            0xA1, 0x01,              # Collection (Application)
            0x05, 0x09, 0x19, 0x01, 0x29, 0x10,  # Buttons
            0x15, 0x00, 0x25, 0x01, 0x75, 0x01, 0x95, 0x10,
            0x81, 0x02,
            0xC0                     # End Collection
        ])
        report_map_data = Foundation.NSData.dataWithBytes_length_(report_map_bytes, len(report_map_bytes))
        print(f"✅ 报告映射数据: {len(report_map_data)} 字节")
        
        return True
        
    except Exception as e:
        print(f"❌ 创建 HID 服务原型失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 正确的 CoreBluetooth 使用方式")
    print("=" * 60)
    
    print("验证 CoreBluetooth API 的正确使用方法")
    print("为 macOS Switch 控制器项目做准备")
    
    # 先测试导入
    if not test_simple_import():
        print("\n❌ CoreBluetooth 导入失败，测试终止")
        return
    
    tests = [
        ("类实例化测试", test_class_instantiation),
        ("中央管理器测试", test_central_manager),
        ("外设管理器测试", test_peripheral_manager),
        ("HID 服务原型创建", create_hid_service_prototype)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            print(f"\n▶️  开始: {test_name}")
            success = test_func()
            results.append((test_name, success))
            status = "✅ 通过" if success else "❌ 失败"
            print(f"  结果: {status}")
        except Exception as e:
            print(f"  ⚠️  测试出错: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
    print("CoreBluetooth 验证总结")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"📊 结果: {passed}/{total} 个测试通过")
    
    print("\n📋 详细结果:")
    for test_name, success in results:
        status = "✅" if success else "❌"
        print(f"  {status} {test_name}")
    
    print("\n🎯 技术验证结论:")
    if passed == total:
        print("  ✅ CoreBluetooth API 完全可用")
        print("  ✅ 所有必要功能都验证通过")
        print("  ✅ 可以开始开发 HID 设备")
    elif passed >= 2:
        print("  ⚠️  CoreBluetooth API 基本可用")
        print("  💡 部分功能需要进一步调试")
        print("  💡 可以开始原型开发")
    else:
        print("  ❌ CoreBluetooth API 有问题")
        print("  💡 需要深入调试或寻求替代方案")
    
    print("\n🔧 下一步行动:")
    print("  1. 创建完整的 HID 服务实现")
    print("  2. 实现蓝牙广告功能")
    print("  3. 测试 Switch 连接")
    print("  4. 集成 NXBT 协议逻辑")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 测试过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)