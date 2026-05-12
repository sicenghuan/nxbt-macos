"""
控制器管理类
提供高级 API 接口
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Tuple, Any, Callable
from enum import Enum

from .bluetooth import BluetoothHIDDevice, BluetoothState
from .hid import HIDReport, Button, Stick, HIDDeviceType
from .protocol import SwitchProtocol, ControllerType as ProtocolControllerType

logger = logging.getLogger(__name__)

class ControllerType(Enum):
    """控制器类型（用户友好版本）"""
    PRO_CONTROLLER = "pro"
    JOYCON_LEFT = "joycon_left"
    JOYCON_RIGHT = "joycon_right"
    
    @classmethod
    def from_string(cls, value: str):
        """从字符串创建枚举"""
        value = value.lower().replace("-", "_")
        for member in cls:
            if member.value == value:
                return member
        raise ValueError(f"未知的控制器类型: {value}")

class Controller:
    """
    控制器主类
    
    提供简单易用的 API 来控制 Switch。
    """
    
    def __init__(
        self,
        controller_type: str = "pro",
        device_name: str = "Nintendo Switch Controller",
        auto_connect: bool = True
    ):
        """
        初始化控制器
        
        Args:
            controller_type: 控制器类型 ("pro", "joycon_left", "joycon_right")
            device_name: 设备名称
            auto_connect: 是否自动连接
        """
        # 控制器类型
        self.controller_type = ControllerType.from_string(controller_type)
        
        # 映射到协议类型
        self.protocol_type = self._map_to_protocol_type(self.controller_type)
        
        # 核心组件
        self.bluetooth_device = BluetoothHIDDevice(device_name=device_name)
        self.hid_report = HIDReport(HIDDeviceType.GAMEPAD)
        self.protocol = SwitchProtocol(
            controller_type=self.protocol_type,
            bt_address=self._get_mac_address()
        )
        
        # 状态
        self.is_connected = False
        self.is_advertising = False
        self.auto_connect = auto_connect
        
        # 连接任务
        self._connection_task = None
        self._report_task = None
        
        # 回调函数
        self._connection_callbacks = []
        self._input_callbacks = []
        
        # 设置回调
        self.bluetooth_device.set_connection_callback(self._on_connection_change)
        self.bluetooth_device.set_input_callback(self._on_input_received)
        
        logger.info(f"初始化控制器: {self.controller_type.value}")
    
    def _map_to_protocol_type(self, controller_type: ControllerType) -> ProtocolControllerType:
        """映射到协议控制器类型"""
        mapping = {
            ControllerType.PRO_CONTROLLER: ProtocolControllerType.PRO_CONTROLLER,
            ControllerType.JOYCON_LEFT: ProtocolControllerType.JOYCON_L,
            ControllerType.JOYCON_RIGHT: ProtocolControllerType.JOYCON_R,
        }
        return mapping.get(controller_type, ProtocolControllerType.PRO_CONTROLLER)
    
    def _get_mac_address(self) -> str:
        """获取或生成 MAC 地址"""
        # 这里可以读取系统 MAC 地址或生成虚拟地址
        # 简化实现：生成虚拟地址
        return "00:11:22:33:44:55"
    
    async def connect(self, timeout: float = 30.0) -> bool:
        """
        连接到 Switch
        
        Args:
            timeout: 超时时间（秒）
            
        Returns:
            bool: 是否连接成功
        """
        logger.info("开始连接 Switch...")
        
        try:
            # 1. 设置蓝牙设备
            if not await self.bluetooth_device.setup():
                logger.error("蓝牙设备设置失败")
                return False
            
            # 2. 创建 HID 服务
            if not await self.bluetooth_device.create_hid_service():
                logger.error("创建 HID 服务失败")
                return False
            
            # 3. 开始广告
            if not await self.bluetooth_device.start_advertising():
                logger.error("开始广告失败")
                return False
            
            self.is_advertising = True
            logger.info("正在广告，等待 Switch 连接...")
            
            # 4. 等待连接
            start_time = time.time()
            while time.time() - start_time < timeout:
                if self.is_connected:
                    logger.info("成功连接到 Switch")
                    return True
                
                await asyncio.sleep(0.1)
            
            logger.warning(f"连接超时 ({timeout} 秒)")
            return False
            
        except Exception as e:
            logger.error(f"连接失败: {e}")
            return False
    
    async def disconnect(self):
        """断开连接"""
        logger.info("断开连接...")
        
        # 停止广告
        await self.bluetooth_device.stop_advertising()
        self.is_advertising = False
        
        # 清理资源
        await self.bluetooth_device.cleanup()
        
        # 更新状态
        self.is_connected = False
        
        logger.info("已断开连接")
    
    async def press_button(self, button: str, duration: float = 0.1):
        """
        按下按钮
        
        Args:
            button: 按钮名称 (如 "A", "B", "X", "Y")
            duration: 按下持续时间（秒）
        """
        try:
            button_enum = Button(button.upper())
            
            # 创建按下报告
            report = self.hid_report.create_test_report(button_enum)
            
            # 发送报告
            await self._send_report(report)
            
            logger.info(f"按下按钮: {button}")
            
            # 等待指定时间
            await asyncio.sleep(duration)
            
            # 创建释放报告
            release_report = self.hid_report.create_test_report()
            await self._send_report(release_report)
            
            logger.info(f"释放按钮: {button}")
            
        except ValueError:
            logger.error(f"未知的按钮: {button}")
        except Exception as e:
            logger.error(f"按下按钮失败: {e}")
    
    async def press_buttons(self, buttons: List[str], duration: float = 0.1):
        """
        同时按下多个按钮
        
        Args:
            buttons: 按钮名称列表
            duration: 按下持续时间（秒）
        """
        try:
            button_enums = [Button(button.upper()) for button in buttons]
            
            # 创建按下报告
            report = self.hid_report.create_macro_report(button_enums)
            
            # 发送报告
            await self._send_report(report)
            
            logger.info(f"按下多个按钮: {', '.join(buttons)}")
            
            # 等待指定时间
            await asyncio.sleep(duration)
            
            # 创建释放报告
            release_report = self.hid_report.create_test_report()
            await self._send_report(release_report)
            
            logger.info(f"释放多个按钮: {', '.join(buttons)}")
            
        except Exception as e:
            logger.error(f"按下多个按钮失败: {e}")
    
    async def tilt_stick(self, stick: str, x: int, y: int, 
                        duration: float = 0.1, 
                        release: bool = True):
        """
        倾斜摇杆
        
        Args:
            stick: 摇杆类型 ("left" 或 "right")
            x: X 轴位置 (-127 到 127)
            y: Y 轴位置 (-127 到 127)
            duration: 保持时间（秒）
            release: 是否自动回中
        """
        try:
            stick_enum = Stick(stick.upper())
            
            # 设置摇杆位置
            self.hid_report.set_stick_position(stick_enum, x, y)
            
            # 生成报告
            report = self.hid_report.generate_report()
            
            # 发送报告
            await self._send_report(report)
            
            logger.info(f"倾斜摇杆 {stick}: X={x}, Y={y}")
            
            # 等待指定时间
            await asyncio.sleep(duration)
            
            # 如果需要回中
            if release:
                self.hid_report.set_stick_position(stick_enum, 0, 0)
                release_report = self.hid_report.generate_report()
                await self._send_report(release_report)
                
                logger.info(f"摇杆 {stick} 回中")
            
        except ValueError:
            logger.error(f"未知的摇杆: {stick}")
        except Exception as e:
            logger.error(f"倾斜摇杆失败: {e}")
    
    async def send_raw_report(self, report_data: bytes):
        """
        发送原始 HID 报告
        
        Args:
            report_data: 原始报告数据
        """
        if not self.is_connected:
            logger.warning("未连接，无法发送报告")
            return False
        
        try:
            # 通过蓝牙发送
            success = await self.bluetooth_device.send_input_report(report_data)
            
            if success:
                logger.debug(f"发送原始报告: {len(report_data)} 字节")
            else:
                logger.warning("发送原始报告失败")
            
            return success
            
        except Exception as e:
            logger.error(f"发送原始报告异常: {e}")
            return False
    
    async def _send_report(self, report_data: bytes) -> bool:
        """
        内部方法：发送报告
        
        Args:
            report_data: 报告数据
            
        Returns:
            bool: 是否发送成功
        """
        # 如果需要，可以通过协议处理器处理
        # processed_report = self.protocol.create_simple_input_report(...)
        
        # 发送报告
        return await self.send_raw_report(report_data)
    
    def _on_connection_change(self, connected: bool, central: Any = None):
        """
        连接状态变化回调
        
        Args:
            connected: 是否已连接
            central: 中央设备对象
        """
        self.is_connected = connected
        
        if connected:
            logger.info(f"已连接到中央设备")
        else:
            logger.info("与中央设备断开连接")
        
        # 调用用户回调
        for callback in self._connection_callbacks:
            try:
                callback(connected)
            except Exception as e:
                logger.error(f"连接回调异常: {e}")
    
    def _on_input_received(self, characteristic_uuid: str, data: bytes):
        """
        输入接收回调
        
        Args:
            characteristic_uuid: 特征 UUID
            data: 接收到的数据
        """
        logger.debug(f"收到输入: {characteristic_uuid}, {len(data)} 字节")
        
        # 处理协议命令
        self.protocol.process_commands(data)
        
        # 获取回复
        reply = self.protocol.get_report()
        
        # 发送回复（如果需要）
        if reply:
            asyncio.create_task(self.send_raw_report(reply))
        
        # 调用用户回调
        for callback in self._input_callbacks:
            try:
                callback(characteristic_uuid, data)
            except Exception as e:
                logger.error(f"输入回调异常: {e}")
    
    def add_connection_callback(self, callback: Callable[[bool], None]):
        """
        添加连接状态回调
        
        Args:
            callback: 回调函数，接收一个布尔参数（是否连接）
        """
        self._connection_callbacks.append(callback)
    
    def add_input_callback(self, callback: Callable[[str, bytes], None]):
        """
        添加输入接收回调
        
        Args:
            callback: 回调函数，接收两个参数（特征 UUID, 数据）
        """
        self._input_callbacks.append(callback)
    
    def remove_connection_callback(self, callback: Callable[[bool], None]):
        """移除连接状态回调"""
        if callback in self._connection_callbacks:
            self._connection_callbacks.remove(callback)
    
    def remove_input_callback(self, callback: Callable[[str, bytes], None]):
        """移除输入接收回调"""
        if callback in self._input_callbacks:
            self._input_callbacks.remove(callback)
    
    def get_status(self) -> Dict[str, Any]:
        """
        获取控制器状态
        
        Returns:
            Dict: 状态信息
        """
        return {
            "controller_type": self.controller_type.value,
            "is_connected": self.is_connected,
            "is_advertising": self.is_advertising,
            "bluetooth_state": str(self.bluetooth_device.get_state()),
            "device_info_queried": self.protocol.device_info_queried,
        }
    
    async def run_macro(self, macro_commands: List[Dict], delay: float = 0.1):
        """
        运行宏命令
        
        Args:
            macro_commands: 宏命令列表
            delay: 命令间延迟（秒）
            
        宏命令格式:
        [
            {"type": "button", "button": "A", "duration": 0.1},
            {"type": "stick", "stick": "left", "x": 100, "y": 0, "duration": 0.5},
            {"type": "delay", "duration": 1.0},
        ]
        """
        logger.info(f"开始运行宏，包含 {len(macro_commands)} 个命令")
        
        for i, command in enumerate(macro_commands):
            cmd_type = command.get("type")
            
            try:
                if cmd_type == "button":
                    button = command.get("button")
                    duration = command.get("duration", 0.1)
                    await self.press_button(button, duration)
                
                elif cmd_type == "stick":
                    stick = command.get("stick")
                    x = command.get("x", 0)
                    y = command.get("y", 0)
                    duration = command.get("duration", 0.1)
                    release = command.get("release", True)
                    await self.tilt_stick(stick, x, y, duration, release)
                
                elif cmd_type == "delay":
                    duration = command.get("duration", 1.0)
                    logger.info(f"延迟 {duration} 秒")
                    await asyncio.sleep(duration)
                
                else:
                    logger.warning(f"未知的宏命令类型: {cmd_type}")
                
                # 命令间延迟
                if i < len(macro_commands) - 1:
                    await asyncio.sleep(delay)
                    
            except Exception as e:
                logger.error(f"执行宏命令失败: {command}, 错误: {e}")
        
        logger.info("宏命令执行完成")
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        if self.auto_connect:
            await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.disconnect()