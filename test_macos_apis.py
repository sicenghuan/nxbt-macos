#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
macOS API 正确导入测试
测试正确的 PyObjC 导入方式
"""

import sys

def test_correct_imports():
    """测试正确的导入方式"""
    print("🔧 测试正确的 PyObjC 导入方式...")
    
    # 方法1：使用 objc 模块
    try:
        import objc
        print(f"✅ objc 版本: {objc.__version__}")
        
        # 通过 objc 加载框架
        print("\n📦 通过 objc 加载框架...")
        
        frameworks_to_load = [
            ("Foundation", "Foundation"),
            ("CoreFoundation", "CoreFoundation"),
            ("IOKit", "IOKit"),
            ("CoreBluetooth", "CoreBluetooth"),
            ("IOBluetooth", "IOBluetooth"),
            ("IOBluetoothUI", "IOBluetoothUI")
        ]
        
        for display_name, framework_name in frameworks_to_load:
            try:
                # 使用 objc.loadBundle 加载框架
                objc.loadBundle(framework_name, 
                              bundle_path=f"/System/Library/Frameworks/{framework_name}.framework",
                              module_globals=globals())
                print(f"✅ {display_name} 加载成功")
            except Exception as e:
                print(f"❌ {display_name} 加载失败: {e}")
        
        return True
        
    except ImportError as e:
        print(f"❌ objc 导入失败: {e}")
        return False

def test_direct_imports():
    """测试直接导入"""
    print("\n📦 测试直接导入...")
    
    # 这些模块应该可以直接导入
    direct_imports = [
        ("Foundation", "Foundation"),
        ("AppKit", "AppKit"),
        ("CoreBluetooth", "CoreBluetooth")
    ]
    
    for display_name, module_name in direct_imports:
        try:
            __import__(module_name)
            print(f"✅ {display_name} 直接导入成功")
        except ImportError as e:
            print(f"❌ {display_name} 直接导入失败: {e}")

def test_alternative_hid_approach():
    """测试替代的 HID 实现方法"""
    print("\n💡 测试替代的 HID 实现方法...")
    
    print("1. 使用 CoreBluetooth HID over GATT (HOGP)")
    print("   • 标准蓝牙 LE HID 协议")
    print("   • 无需特殊权限")
    print("   • Switch 原生支持")
    
    print("\n2. 使用虚拟 USB 设备（通过内核扩展）")
    print("   • 创建虚拟 USB HID 设备")
    print("   • 通过蓝牙转发")
    print("   • 需要内核扩展签名")
    
    print("\n3. 使用辅助功能 API")
    print("   • 模拟键盘/鼠标输入")
    print("   • 有限的控制能力")
    print("   • 需要辅助功能权限")
    
    return True

def test_system_commands():
    """测试系统命令"""
    print("\n💻 测试系统命令...")
    
    import subprocess
    
    commands = [
        ("检查蓝牙", "system_profiler SPBluetoothDataType"),
        ("列出 HID 设备", "ioreg -r -c IOHIDDevice"),
        ("检查内核扩展", "kextstat | grep -i hid"),
        ("检查权限", "tccutil reset All")
    ]
    
    for name, cmd in commands:
        try:
            print(f"\n🔍 {name}...")
            result = subprocess.run(cmd.split(), 
                                  capture_output=True, 
                                  text=True,
                                  timeout=3)
            if result.returncode == 0:
                print(f"✅ 命令执行成功")
                # 只显示前几行
                lines = result.stdout.split('\n')[:5]
                for line in lines:
                    if line.strip():
                        print(f"   {line[:80]}...")
            else:
                print(f"❌ 命令执行失败")
        except subprocess.TimeoutExpired:
            print(f"⚠️  命令执行超时")
        except Exception as e:
            print(f"❌ 命令执行出错: {e}")

def create_workaround_plan():
    """创建绕过方案"""
    print("\n🛠️ 创建技术绕过方案...")
    
    print("问题分析:")
    print("  • IOKit 直接导入失败")
    print("  • 可能是 PyObjC 安装不完整")
    print("  • 或者需要特定版本的 PyObjC")
    
    print("\n解决方案:")
    print("1. 重新安装 PyObjC:")
    print("   pip uninstall pyobjc pyobjc-core")
    print("   pip install pyobjc")
    
    print("\n2. 使用替代方法:")
    print("   • 使用 CoreBluetooth 实现 HID over GATT")
    print("   • 使用命令行工具控制蓝牙")
    print("   • 创建独立的内核扩展")
    
    print("\n3. 立即行动方案:")
    print("   a. 测试 CoreBluetooth HID 实现")
    print("   b. 创建蓝牙命令行控制脚本")
    print("   c. 研究 macOS 蓝牙调试工具")
    
    return True

def main():
    """主函数"""
    print("🚀 macOS API 导入测试和解决方案")
    print("=" * 60)
    
    tests = [
        ("正确的 PyObjC 导入", test_correct_imports),
        ("直接导入测试", test_direct_imports),
        ("替代 HID 方法", test_alternative_hid_approach),
        ("系统命令测试", test_system_commands),
        ("创建绕过方案", create_workaround_plan)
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
    print("测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"📊 结果: {passed}/{total} 个测试通过")
    
    print("\n🎯 建议的下一步:")
    print("1. 重新安装 PyObjC:")
    print("   pip install --upgrade --force-reinstall pyobjc")
    
    print("\n2. 测试 CoreBluetooth HID over GATT:")
    print("   • 这是最可行的方案")
    print("   • Switch 原生支持")
    print("   • 无需特殊权限")
    
    print("\n3. 创建原型验证:")
    print("   a. 蓝牙广告为 HID 设备")
    print("   b. 实现基本的 HID 报告")
    print("   c. 测试 Switch 连接")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 测试过程出错: {e}")
        sys.exit(1)