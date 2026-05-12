#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试示例
演示如何使用 NXBT for macOS
"""

import asyncio
import logging
from nxbt_macos import Controller

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

async def simple_test():
    """简单测试"""
    print("🎮 NXBT for macOS 简单测试")
    print("=" * 40)
    
    # 创建控制器
    controller = Controller(controller_type="pro")
    
    try:
        # 连接 Switch
        print("1. 连接 Switch...")
        connected = await controller.connect(timeout=20)
        
        if not connected:
            print("❌ 连接失败")
            return
        
        print("✅ 连接成功!")
        print()
        
        # 测试按钮
        print("2. 测试按钮...")
        await controller.press_button("A", duration=0.2)
        await asyncio.sleep(0.5)
        
        await controller.press_button("B", duration=0.2)
        await asyncio.sleep(0.5)
        
        # 测试摇杆
        print("3. 测试摇杆...")
        await controller.tilt_stick("left", x=100, y=0, duration=0.3)
        await asyncio.sleep(0.5)
        
        await controller.tilt_stick("left", x=-100, y=0, duration=0.3)
        await asyncio.sleep(0.5)
        
        # 测试多个按钮
        print("4. 测试多个按钮...")
        await controller.press_buttons(["A", "B"], duration=0.3)
        await asyncio.sleep(0.5)
        
        # 获取状态
        print("5. 获取状态...")
        status = controller.get_status()
        print(f"   控制器类型: {status['controller_type']}")
        print(f"   连接状态: {status['is_connected']}")
        print(f"   蓝牙状态: {status['bluetooth_state']}")
        print()
        
        print("✅ 测试完成!")
        
    except KeyboardInterrupt:
        print("\n⏹️  测试被用户中断")
    except Exception as e:
        print(f"❌ 测试错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 断开连接
        print("\n断开连接...")
        await controller.disconnect()
        print("🎉 测试结束!")

async def macro_example():
    """宏示例"""
    print("\n📜 宏命令示例")
    print("=" * 40)
    
    controller = Controller(controller_type="pro")
    
    try:
        # 连接
        print("连接中...")
        connected = await controller.connect(timeout=10)
        
        if not connected:
            print("❌ 连接失败")
            return
        
        # 定义宏命令
        macro_commands = [
            {"type": "button", "button": "A", "duration": 0.1},
            {"type": "delay", "duration": 0.5},
            {"type": "button", "button": "B", "duration": 0.1},
            {"type": "delay", "duration": 0.5},
            {"type": "stick", "stick": "right", "x": 100, "y": 0, "duration": 0.3},
            {"type": "stick", "stick": "right", "x": -100, "y": 0, "duration": 0.3},
            {"type": "stick", "stick": "right", "x": 0, "y": 100, "duration": 0.3},
            {"type": "stick", "stick": "right", "x": 0, "y": -100, "duration": 0.3},
        ]
        
        print("运行宏命令...")
        await controller.run_macro(macro_commands, delay=0.2)
        
        print("✅ 宏命令执行完成!")
        
    except Exception as e:
        print(f"❌ 宏示例错误: {e}")
    
    finally:
        await controller.disconnect()

def main():
    """主函数"""
    print("🚀 NXBT for macOS 示例")
    print()
    
    # 运行简单测试
    asyncio.run(simple_test())
    
    # 运行宏示例
    asyncio.run(macro_example())
    
    print("\n🎮 更多功能请参考文档!")

if __name__ == "__main__":
    main()