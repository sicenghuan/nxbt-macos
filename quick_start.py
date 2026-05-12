#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NXBT for macOS 快速开始示例
"""

import asyncio
import time

async def quick_demo():
    """
    快速演示 NXBT for macOS 的基本功能
    注意：这需要实际的 Switch 主机才能完整测试连接
    """
    print("🎮 NXBT for macOS 快速开始演示")
    print("=" * 50)
    
    try:
        from nxbt_macos import Controller
        
        # 1. 创建控制器
        print("\n1️⃣ 创建 Pro 控制器...")
        controller = Controller(controller_type="pro")
        print(f"   ✅ 控制器类型: {controller.controller_type}")
        
        # 2. 显示连接说明
        print("\n2️⃣ 连接说明:")
        print("   • 确保 Nintendo Switch 在控制器配对页面")
        print("   • Switch 会显示 'Pro Controller' 等待连接")
        print("   • 首次连接可能需要 macOS 蓝牙权限")
        
        # 3. 模拟连接流程
        print("\n3️⃣ 模拟连接流程:")
        print("   ⚠️  注意: 这是一个模拟演示，需要实际 Switch 才能测试完整连接")
        print("   - 检查蓝牙状态... [模拟完成]")
        print("   - 初始化 HID 服务... [模拟完成]")
        print("   - 等待 Switch 连接... [需要实际设备]")
        
        # 4. 演示基本操作
        print("\n4️⃣ 基本操作演示:")
        print("   - 按下 A 按钮: controller.press_button('A')")
        print("   - 按下 B 按钮: controller.press_button('B')")
        print("   - 倾斜左摇杆: controller.tilt_stick('left', x=100, y=0)")
        print("   - 按下方向键: controller.press_button('DPAD_UP')")
        
        # 5. 创建配置文件
        print("\n5️⃣ 创建配置文件...")
        import os
        config_dir = os.path.expanduser("~/.nxbt_macos")
        os.makedirs(config_dir, exist_ok=True)
        
        config_file = os.path.join(config_dir, "config.yaml")
        config_content = """# NXBT for macOS 配置文件
controller:
  type: pro  # pro, joycon_left, joycon_right
  name: "Nintendo Switch Controller"
  vendor_id: 0x057E
  product_id: 0x2009

bluetooth:
  auto_connect: true
  reconnect_attempts: 3

input:
  default_press_duration: 0.1  # 秒
  stick_deadzone: 5  # 百分比

macros:
  # 宏定义示例
  jump:
    - press_button: "A"
      duration: 0.1
    
  menu_navigation:
    - press_button: "DPAD_DOWN"
      duration: 0.2
    - press_button: "A"
      duration: 0.1
"""
        
        with open(config_file, "w") as f:
            f.write(config_content)
        print(f"   ✅ 配置文件已创建: {config_file}")
        
        # 6. 使用说明
        print("\n6️⃣ 使用说明:")
        print("   命令行使用:")
        print("     nxbt-macos start          # 启动控制器")
        print("     nxbt-macos press A        # 按下 A 按钮")
        print("     nxbt-macos press B --duration 0.5")
        print("     nxbt-macos stick left --x 100 --y 0")
        print("     nxbt-macos status         # 检查状态")
        
        print("\n   Python API 使用:")
        print("     from nxbt_macos import Controller")
        print("     controller = Controller('pro')")
        print("     await controller.connect()")
        print("     await controller.press_button('A')")
        print("     await controller.disconnect()")
        
        print("\n🎉 演示完成！")
        print("\n📋 实际测试步骤:")
        print("   1. 打开 Nintendo Switch 的控制器配对页面")
        print("   2. 运行: python3 -m nxbt_macos.cli start")
        print("   3. 在 Switch 上选择 'Pro Controller' 连接")
        print("   4. 连接成功后，测试按钮: nxbt-macos press A")
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("\n🔧 请确保已正确安装:")
        print("   pip install -e .")
    except Exception as e:
        print(f"❌ 运行错误: {e}")

def main():
    """主函数"""
    asyncio.run(quick_demo())

if __name__ == "__main__":
    main()