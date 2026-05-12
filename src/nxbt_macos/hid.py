"""
HID 协议实现
处理 HID 报告生成和解析
"""

import struct
import logging
from enum import Enum
from typing import Dict, List, Tuple, Optional, Any

logger = logging.getLogger(__name__)

class HIDDeviceType(Enum):
    """HID 设备类型"""
    KEYBOARD = 1
    MOUSE = 2
    GAMEPAD = 3
    JOYSTICK = 4

class Button(Enum):
    """Switch 控制器按钮"""
    A = "A"
    B = "B"
    X = "X"
    Y = "Y"
    L = "L"
    R = "R"
    ZL = "ZL"
    ZR = "ZR"
    MINUS = "MINUS"
    PLUS = "PLUS"
    L_STICK = "L_STICK"
    R_STICK = "R_STICK"
    HOME = "HOME"
    CAPTURE = "CAPTURE"
    DPAD_UP = "DPAD_UP"
    DPAD_DOWN = "DPAD_DOWN"
    DPAD_LEFT = "DPAD_LEFT"
    DPAD_RIGHT = "DPAD_RIGHT"

class Stick(Enum):
    """摇杆类型"""
    LEFT = "LEFT"
    RIGHT = "RIGHT"

class HIDReport:
    """
    HID 报告生成器
    
    生成 Switch 控制器标准的 HID 报告。
    """
    
    # 报告大小（Switch Pro Controller 标准）
    REPORT_SIZE = 50
    
    def __init__(self, controller_type: HIDDeviceType = HIDDeviceType.GAMEPAD):
        """
        初始化 HID 报告生成器
        
        Args:
            controller_type: 控制器类型
        """
        self.controller_type = controller_type
        self.button_states = {button: False for button in Button}
        self.stick_positions = {
            Stick.LEFT: {"x": 0, "y": 0},
            Stick.RIGHT: {"x": 0, "y": 0}
        }
        
        # 报告计数器
        self.report_counter = 0
        
        logger.info(f"初始化 HID 报告生成器: {controller_type}")
    
    def set_button_state(self, button: Button, pressed: bool):
        """
        设置按钮状态
        
        Args:
            button: 按钮
            pressed: 是否按下
        """
        self.button_states[button] = pressed
        logger.debug(f"按钮 {button.value} {'按下' if pressed else '释放'}")
    
    def set_stick_position(self, stick: Stick, x: int, y: int):
        """
        设置摇杆位置
        
        Args:
            stick: 摇杆类型
            x: X 轴位置 (-127 到 127)
            y: Y 轴位置 (-127 到 127)
        """
        # 限制范围
        x = max(-127, min(127, x))
        y = max(-127, min(127, y))
        
        self.stick_positions[stick] = {"x": x, "y": y}
        logger.debug(f"摇杆 {stick.value}: X={x}, Y={y}")
    
    def generate_report(self) -> bytes:
        """
        生成 HID 报告
        
        Returns:
            bytes: HID 报告数据
        """
        # 创建报告缓冲区
        report = bytearray(self.REPORT_SIZE)
        
        # 报告 ID (0x30 for input report)
        report[0] = 0x30
        
        # 计时器 (低8位)
        self.report_counter = (self.report_counter + 1) & 0xFF
        report[1] = self.report_counter
        
        # 电池状态和连接信息
        report[2] = 0x90  # 电池满电，有线连接
        
        # 按钮状态 (3个字节)
        button_bytes = self._pack_buttons()
        report[3:6] = button_bytes
        
        # 左摇杆 (3个字节)
        left_stick_bytes = self._pack_stick(self.stick_positions[Stick.LEFT])
        report[6:9] = left_stick_bytes
        
        # 右摇杆 (3个字节)
        right_stick_bytes = self._pack_stick(self.stick_positions[Stick.RIGHT])
        report[9:12] = right_stick_bytes
        
        # 振动和扩展数据 (保持为0)
        # report[12:] = bytes(self.REPORT_SIZE - 12)
        
        logger.debug(f"生成 HID 报告: {len(report)} 字节")
        return bytes(report)
    
    def _pack_buttons(self) -> bytes:
        """
        打包按钮状态为3个字节
        
        Returns:
            bytes: 按钮状态字节
        """
        # Switch 按钮位映射
        button_bits = {
            Button.Y: 0,
            Button.X: 1,
            Button.B: 2,
            Button.A: 3,
            Button.R: 4,
            Button.ZR: 5,
            Button.MINUS: 6,
            Button.PLUS: 7,
            Button.R_STICK: 8,
            Button.L_STICK: 9,
            Button.HOME: 10,
            Button.CAPTURE: 11,
            Button.DPAD_DOWN: 12,
            Button.DPAD_UP: 13,
            Button.DPAD_RIGHT: 14,
            Button.DPAD_LEFT: 15,
            Button.L: 16,
            Button.ZL: 17,
        }
        
        # 创建位掩码
        bitmask = 0
        for button, bit in button_bits.items():
            if self.button_states.get(button, False):
                bitmask |= (1 << bit)
        
        # 打包为3个字节
        return bitmask.to_bytes(3, 'little')
    
    def _pack_stick(self, stick_data: Dict[str, int]) -> bytes:
        """
        打包摇杆数据为3个字节
        
        Args:
            stick_data: 摇杆数据 {'x': int, 'y': int}
            
        Returns:
            bytes: 摇杆数据字节
        """
        x = stick_data['x']
        y = stick_data['y']
        
        # 将 -127..127 映射到 0..255
        x_byte = (x + 128) & 0xFF
        y_byte = (y + 128) & 0xFF
        
        # 第三个字节似乎是精度或扩展数据，设为0
        return bytes([x_byte, y_byte, 0])
    
    def create_report_map(self) -> bytes:
        """
        创建 HID 报告映射描述符
        
        Returns:
            bytes: HID 报告映射数据
        """
        # Switch Pro Controller 的简化 HID 报告映射
        report_map = bytes([
            # Usage Page (Generic Desktop)
            0x05, 0x01,
            # Usage (Game Pad)
            0x09, 0x05,
            # Collection (Application)
            0xA1, 0x01,
            
            # 报告 ID
            0x85, 0x30,
            
            # 按钮 (16个按钮)
            0x05, 0x09,        # Usage Page (Button)
            0x19, 0x01,        # Usage Minimum (1)
            0x29, 0x10,        # Usage Maximum (16)
            0x15, 0x00,        # Logical Minimum (0)
            0x25, 0x01,        # Logical Maximum (1)
            0x75, 0x01,        # Report Size (1)
            0x95, 0x10,        # Report Count (16)
            0x81, 0x02,        # Input (Data,Var,Abs)
            
            # 摇杆 (左摇杆 X/Y)
            0x05, 0x01,        # Usage Page (Generic Desktop)
            0x09, 0x30,        # Usage (X)
            0x09, 0x31,        # Usage (Y)
            0x15, 0x81,        # Logical Minimum (-127)
            0x25, 0x7F,        # Logical Maximum (127)
            0x75, 0x08,        # Report Size (8)
            0x95, 0x02,        # Report Count (2)
            0x81, 0x02,        # Input (Data,Var,Abs)
            
            # 摇杆 (右摇杆 X/Y)
            0x09, 0x32,        # Usage (Z)
            0x09, 0x33,        # Usage (Rx)
            0x15, 0x81,        # Logical Minimum (-127)
            0x25, 0x7F,        # Logical Maximum (127)
            0x75, 0x08,        # Report Size (8)
            0x95, 0x02,        # Report Count (2)
            0x81, 0x02,        # Input (Data,Var,Abs)
            
            # 结束集合
            0xC0
        ])
        
        logger.info(f"创建 HID 报告映射: {len(report_map)} 字节")
        return report_map
    
    def parse_report(self, report_data: bytes) -> Dict[str, Any]:
        """
        解析 HID 报告
        
        Args:
            report_data: HID 报告数据
            
        Returns:
            Dict: 解析后的数据
        """
        if len(report_data) < 12:
            logger.warning(f"报告数据过短: {len(report_data)} 字节")
            return {}
        
        try:
            result = {
                "report_id": report_data[0],
                "counter": report_data[1],
                "battery": (report_data[2] >> 4) & 0x0F,
                "connection": report_data[2] & 0x0F,
            }
            
            # 解析按钮
            button_bytes = report_data[3:6]
            button_mask = int.from_bytes(button_bytes, 'little')
            
            # 按钮映射（与 _pack_buttons 对应）
            button_mapping = [
                ("Y", 0), ("X", 1), ("B", 2), ("A", 3),
                ("R", 4), ("ZR", 5), ("MINUS", 6), ("PLUS", 7),
                ("R_STICK", 8), ("L_STICK", 9), ("HOME", 10), ("CAPTURE", 11),
                ("DPAD_DOWN", 12), ("DPAD_UP", 13), ("DPAD_RIGHT", 14), ("DPAD_LEFT", 15),
                ("L", 16), ("ZL", 17)
            ]
            
            pressed_buttons = []
            for name, bit in button_mapping:
                if button_mask & (1 << bit):
                    pressed_buttons.append(name)
            
            result["buttons"] = pressed_buttons
            
            # 解析摇杆
            if len(report_data) >= 12:
                # 左摇杆
                left_x = (report_data[6] - 128) if report_data[6] != 0 else 0
                left_y = (report_data[7] - 128) if report_data[7] != 0 else 0
                result["left_stick"] = {"x": left_x, "y": left_y}
                
                # 右摇杆
                right_x = (report_data[9] - 128) if report_data[9] != 0 else 0
                right_y = (report_data[10] - 128) if report_data[10] != 0 else 0
                result["right_stick"] = {"x": right_x, "y": right_y}
            
            logger.debug(f"解析 HID 报告: {result}")
            return result
            
        except Exception as e:
            logger.error(f"解析 HID 报告失败: {e}")
            return {}
    
    def create_test_report(self, button: Optional[Button] = None) -> bytes:
        """
        创建测试报告
        
        Args:
            button: 要按下的按钮（可选）
            
        Returns:
            bytes: 测试报告数据
        """
        # 重置所有按钮
        for btn in self.button_states:
            self.button_states[btn] = False
        
        # 重置摇杆
        self.stick_positions[Stick.LEFT] = {"x": 0, "y": 0}
        self.stick_positions[Stick.RIGHT] = {"x": 0, "y": 0}
        
        # 如果指定了按钮，则按下
        if button:
            self.button_states[button] = True
        
        # 生成报告
        return self.generate_report()
    
    def create_macro_report(self, buttons: List[Button], 
                           left_stick: Optional[Tuple[int, int]] = None,
                           right_stick: Optional[Tuple[int, int]] = None) -> bytes:
        """
        创建宏报告
        
        Args:
            buttons: 要按下的按钮列表
            left_stick: 左摇杆位置 (x, y)
            right_stick: 右摇杆位置 (x, y)
            
        Returns:
            bytes: 宏报告数据
        """
        # 重置所有按钮
        for btn in self.button_states:
            self.button_states[btn] = False
        
        # 设置指定按钮
        for button in buttons:
            self.button_states[button] = True
        
        # 设置摇杆位置
        if left_stick:
            self.stick_positions[Stick.LEFT] = {"x": left_stick[0], "y": left_stick[1]}
        
        if right_stick:
            self.stick_positions[Stick.RIGHT] = {"x": right_stick[0], "y": right_stick[1]}
        
        # 生成报告
        return self.generate_report()