"""
命令行界面
提供命令行工具
"""

import asyncio
import sys
import logging
import time
import click
from typing import Optional, List

from .controller import Controller
from .bluetooth import BluetoothState

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@click.group()
@click.version_option(version="0.1.0")
def cli():
    """NXBT for macOS - Nintendo Switch 蓝牙控制器"""
    pass

@cli.command()
@click.option('--controller', '-c', default='pro', 
              help='控制器类型 (pro, joycon_left, joycon_right)')
@click.option('--name', '-n', default='Nintendo Switch Controller',
              help='设备名称')
@click.option('--timeout', '-t', default=30, type=int,
              help='连接超时时间（秒）')
def start(controller: str, name: str, timeout: int):
    """启动控制器并连接 Switch"""
    
    async def run():
        click.echo(f"🚀 启动 {controller} 控制器...")
        click.echo(f"设备名称: {name}")
        click.echo(f"超时时间: {timeout} 秒")
        click.echo("")
        
        try:
            # 创建控制器
            controller_obj = Controller(
                controller_type=controller,
                device_name=name,
                auto_connect=False
            )
            
            # 连接
            click.echo("🔗 正在连接 Switch...")
            connected = await controller_obj.connect(timeout=timeout)
            
            if connected:
                click.echo("✅ 成功连接到 Switch!")
                click.echo("")
                click.echo("控制说明:")
                click.echo("  • 按 Ctrl+C 断开连接")
                click.echo("  • 使用其他命令发送输入")
                
                # 保持连接
                try:
                    while True:
                        await asyncio.sleep(1)
                except KeyboardInterrupt:
                    click.echo("\n⏹️  用户中断")
            else:
                click.echo("❌ 连接失败")
                click.echo("请检查:")
                click.echo("  1. Switch 蓝牙是否开启")
                click.echo("  2. Switch 是否在控制器配对页面")
                click.echo("  3. macOS 蓝牙权限")
            
            # 断开连接
            await controller_obj.disconnect()
            
        except Exception as e:
            click.echo(f"❌ 错误: {e}")
            import traceback
            traceback.print_exc()
    
    asyncio.run(run())

@cli.command()
@click.argument('button')
@click.option('--duration', '-d', default=0.1, type=float,
              help='按下持续时间（秒）')
@click.option('--controller', '-c', default='pro',
              help='控制器类型')
def press(button: str, duration: float, controller: str):
    """按下按钮"""
    
    async def run():
        click.echo(f"🎮 按下按钮: {button}")
        click.echo(f"持续时间: {duration} 秒")
        
        try:
            controller_obj = Controller(controller_type=controller)
            
            # 连接
            click.echo("连接中...")
            connected = await controller_obj.connect(timeout=10)
            
            if not connected:
                click.echo("❌ 连接失败")
                return
            
            # 按下按钮
            await controller_obj.press_button(button, duration)
            click.echo("✅ 按钮操作完成")
            
            # 断开连接
            await controller_obj.disconnect()
            
        except Exception as e:
            click.echo(f"❌ 错误: {e}")
    
    asyncio.run(run())

@cli.command()
@click.argument('stick')
@click.option('--x', default=0, type=int, help='X 轴位置 (-127 到 127)')
@click.option('--y', default=0, type=int, help='Y 轴位置 (-127 到 127)')
@click.option('--duration', '-d', default=0.1, type=float,
              help='保持时间（秒）')
@click.option('--controller', '-c', default='pro',
              help='控制器类型')
def stick(stick: str, x: int, y: int, duration: float, controller: str):
    """倾斜摇杆"""
    
    async def run():
        click.echo(f"🎮 倾斜摇杆: {stick}")
        click.echo(f"位置: X={x}, Y={y}")
        click.echo(f"持续时间: {duration} 秒")
        
        try:
            controller_obj = Controller(controller_type=controller)
            
            # 连接
            click.echo("连接中...")
            connected = await controller_obj.connect(timeout=10)
            
            if not connected:
                click.echo("❌ 连接失败")
                return
            
            # 倾斜摇杆
            await controller_obj.tilt_stick(stick, x, y, duration)
            click.echo("✅ 摇杆操作完成")
            
            # 断开连接
            await controller_obj.disconnect()
            
        except Exception as e:
            click.echo(f"❌ 错误: {e}")
    
    asyncio.run(run())

@cli.command()
@click.option('--controller', '-c', default='pro',
              help='控制器类型')
def status(controller: str):
    """检查控制器状态"""
    
    async def run():
        click.echo("📊 控制器状态检查")
        click.echo("=" * 40)
        
        try:
            controller_obj = Controller(
                controller_type=controller,
                auto_connect=False
            )
            
            # 获取状态（不连接）
            status_info = controller_obj.get_status()
            
            click.echo(f"控制器类型: {status_info['controller_type']}")
            click.echo(f"连接状态: {'已连接' if status_info['is_connected'] else '未连接'}")
            click.echo(f"广告状态: {'正在广告' if status_info['is_advertising'] else '未广告'}")
            click.echo(f"蓝牙状态: {status_info['bluetooth_state']}")
            click.echo(f"设备信息查询: {'已查询' if status_info['device_info_queried'] else '未查询'}")
            
            click.echo("")
            click.echo("✅ 状态检查完成")
            
        except Exception as e:
            click.echo(f"❌ 错误: {e}")
    
    asyncio.run(run())

@cli.command()
@click.argument('macro_file', type=click.Path(exists=True))
@click.option('--controller', '-c', default='pro',
              help='控制器类型')
def macro(macro_file: str, controller: str):
    """运行宏文件"""
    
    async def run():
        click.echo(f"📜 运行宏文件: {macro_file}")
        
        try:
            # 读取宏文件
            import json
            with open(macro_file, 'r') as f:
                macro_commands = json.load(f)
            
            if not isinstance(macro_commands, list):
                click.echo("❌ 宏文件格式错误: 应该是命令列表")
                return
            
            click.echo(f"找到 {len(macro_commands)} 个宏命令")
            
            # 创建控制器
            controller_obj = Controller(controller_type=controller)
            
            # 连接
            click.echo("连接中...")
            connected = await controller_obj.connect(timeout=10)
            
            if not connected:
                click.echo("❌ 连接失败")
                return
            
            # 运行宏
            click.echo("开始运行宏...")
            await controller_obj.run_macro(macro_commands)
            click.echo("✅ 宏执行完成")
            
            # 断开连接
            await controller_obj.disconnect()
            
        except FileNotFoundError:
            click.echo(f"❌ 文件不存在: {macro_file}")
        except json.JSONDecodeError:
            click.echo("❌ 宏文件格式错误: 无效的 JSON")
        except Exception as e:
            click.echo(f"❌ 错误: {e}")
    
    asyncio.run(run())

@cli.command()
def test():
    """运行测试"""
    
    async def run():
        click.echo("🧪 运行测试...")
        click.echo("")
        
        # 测试 1: 蓝牙状态
        click.echo("1. 测试蓝牙状态...")
        try:
            from .bluetooth import BluetoothHIDDevice
            device = BluetoothHIDDevice()
            success = await device.setup()
            
            if success:
                state = device.get_state()
                click.echo(f"   ✅ 蓝牙状态: {state}")
            else:
                click.echo("   ❌ 蓝牙设置失败")
                
            await device.cleanup()
            
        except Exception as e:
            click.echo(f"   ❌ 蓝牙测试失败: {e}")
        
        # 测试 2: HID 报告生成
        click.echo("\n2. 测试 HID 报告生成...")
        try:
            from .hid import HIDReport, Button
            report_gen = HIDReport()
            report = report_gen.create_test_report(Button.A)
            
            if report and len(report) == 50:
                click.echo(f"   ✅ HID 报告生成成功: {len(report)} 字节")
            else:
                click.echo(f"   ❌ HID 报告生成失败: {len(report) if report else 0} 字节")
                
        except Exception as e:
            click.echo(f"   ❌ HID 测试失败: {e}")
        
        # 测试 3: Switch 协议
        click.echo("\n3. 测试 Switch 协议...")
        try:
            from .protocol import SwitchProtocol, ControllerType
            protocol = SwitchProtocol(ControllerType.PRO_CONTROLLER)
            report = protocol.get_report()
            
            if report and len(report) == 50:
                click.echo(f"   ✅ Switch 协议测试成功: {len(report)} 字节")
            else:
                click.echo(f"   ❌ Switch 协议测试失败: {len(report) if report else 0} 字节")
                
        except Exception as e:
            click.echo(f"   ❌ 协议测试失败: {e}")
        
        click.echo("\n🎉 测试完成!")
    
    asyncio.run(run())

@cli.command()
def demo():
    """运行演示"""
    
    async def run():
        click.echo("🎮 NXBT for macOS 演示")
        click.echo("=" * 40)
        
        try:
            # 创建控制器
            controller = Controller(controller_type="pro")
            
            # 连接
            click.echo("1. 连接 Switch...")
            connected = await controller.connect(timeout=20)
            
            if not connected:
                click.echo("❌ 连接失败，演示终止")
                return
            
            click.echo("✅ 连接成功!")
            click.echo("")
            
            # 演示按钮
            click.echo("2. 演示按钮操作...")
            buttons = ["A", "B", "X", "Y"]
            
            for button in buttons:
                click.echo(f"  按下 {button} 按钮...")
                await controller.press_button(button, duration=0.2)
                await asyncio.sleep(0.5)
            
            # 演示摇杆
            click.echo("\n3. 演示摇杆操作...")
            click.echo("  左摇杆向右...")
            await controller.tilt_stick("left", x=100, y=0, duration=0.5)
            await asyncio.sleep(0.5)
            
            click.echo("  左摇杆向左...")
            await controller.tilt_stick("left", x=-100, y=0, duration=0.5)
            await asyncio.sleep(0.5)
            
            click.echo("  摇杆回中...")
            await asyncio.sleep(0.5)
            
            # 演示宏
            click.echo("\n4. 演示宏操作...")
            macro_commands = [
                {"type": "button", "button": "A", "duration": 0.1},
                {"type": "delay", "duration": 0.5},
                {"type": "button", "button": "B", "duration": 0.1},
                {"type": "delay", "duration": 0.5},
                {"type": "stick", "stick": "right", "x": 100, "y": 0, "duration": 0.3},
                {"type": "stick", "stick": "right", "x": -100, "y": 0, "duration": 0.3},
            ]
            
            await controller.run_macro(macro_commands)
            
            # 完成
            click.echo("\n✅ 演示完成!")
            click.echo("")
            click.echo("断开连接...")
            await controller.disconnect()
            click.echo("🎉 演示结束!")
            
        except KeyboardInterrupt:
            click.echo("\n⏹️  演示被用户中断")
        except Exception as e:
            click.echo(f"❌ 演示错误: {e}")
    
    asyncio.run(run())

@cli.command()
def list_buttons():
    """列出所有支持的按钮"""
    click.echo("🎮 支持的按钮:")
    click.echo("=" * 40)
    
    from .hid import Button
    for button in Button:
        click.echo(f"  • {button.value}")
    
    click.echo("")
    click.echo("使用示例:")
    click.echo("  nxbt-macos press A")
    click.echo("  nxbt-macos press B --duration 0.5")

@cli.command()
def list_sticks():
    """列出所有支持的摇杆"""
    click.echo("🎮 支持的摇杆:")
    click.echo("=" * 40)
    
    from .hid import Stick
    for stick in Stick:
        click.echo(f"  • {stick.value.lower()}")
    
    click.echo("")
    click.echo("使用示例:")
    click.echo("  nxbt-macos stick left --x 100 --y 0")
    click.echo("  nxbt-macos stick right --x 0 --y -100")

def main():
    """主入口函数"""
    try:
        cli()
    except KeyboardInterrupt:
        click.echo("\n⏹️  操作被用户中断")
        sys.exit(1)
    except Exception as e:
        click.echo(f"❌ 错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()