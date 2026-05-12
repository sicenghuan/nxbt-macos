"""
Switch 蓝牙协议实现
移植自 NXBT 项目的 protocol.py
"""

import time
import random
import logging
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any

logger = logging.getLogger(__name__)

class SwitchResponses(Enum):
    """Switch 响应类型"""
    NO_DATA = -1
    MALFORMED = -2
    TOO_SHORT = -3
    UNKNOWN_SUBCOMMAND = -4
    REQUEST_DEVICE_INFO = 2
    SET_SHIPMENT = 0x08
    SPI_READ = 0x10
    SET_MODE = 0x03
    TRIGGER_BUTTONS = 0x04
    TOGGLE_IMU = 0x40
    ENABLE_VIBRATION = 0x48
    SET_PLAYER = 0x30
    SET_NFC_IR_STATE = 0x22
    SET_NFC_IR_CONFIG = 0x21

class ControllerType(Enum):
    """控制器类型"""
    JOYCON_L = 1
    JOYCON_R = 2
    PRO_CONTROLLER = 3

class SwitchProtocol:
    """
    Switch 蓝牙协议处理器
    
    移植自 NXBT 项目的 ControllerProtocol 类。
    """
    
    CONTROLLER_INFO = {
        ControllerType.JOYCON_L: {
            "id": 0x01,
            "connection_info": 0x0E
        },
        ControllerType.JOYCON_R: {
            "id": 0x02,
            "connection_info": 0x0E
        },
        ControllerType.PRO_CONTROLLER: {
            "id": 0x03,
            "connection_info": 0x00
        }
    }
    
    VIBRATOR_BYTES = [0xA0, 0xB0, 0xC0, 0x90]
    
    def __init__(
        self,
        controller_type: ControllerType = ControllerType.PRO_CONTROLLER,
        bt_address: str = "00:00:00:00:00:00",
        report_size: int = 50,
        colour_body: Optional[List[int]] = None,
        colour_buttons: Optional[List[int]] = None
    ):
        """
        初始化 Switch 协议处理器
        
        Args:
            controller_type: 控制器类型
            bt_address: 蓝牙 MAC 地址
            report_size: 报告大小
            colour_body: 控制器主体颜色
            colour_buttons: 按钮颜色
        """
        self.bt_address = bt_address
        
        if controller_type in self.CONTROLLER_INFO.keys():
            self.controller_type = controller_type
        else:
            raise ValueError("未知的控制器类型")
        
        self.report = None
        self.report_size = report_size
        self.set_empty_report()
        
        # 输入报告模式
        self.mode = None
        
        # 玩家编号
        self.player_number = None
        
        # 设备信息查询标志
        self.device_info_queried = False
        
        # 标准输入报告属性
        self.timer = 0
        self.timestamp = None
        
        # 电池和连接信息
        self.battery_level = 0x90
        self.connection_info = self.CONTROLLER_INFO[self.controller_type]["connection_info"]
        
        self.button_status = [0x00] * 3
        
        # 摇杆中心值
        if self.controller_type == ControllerType.JOYCON_R:
            self.left_stick_centre = [0x00] * 3
        else:
            self.left_stick_centre = [0x6F, 0xC8, 0x77]
        
        if self.controller_type == ControllerType.JOYCON_L:
            self.right_stick_centre = [0x00] * 3
        else:
            self.right_stick_centre = [0x16, 0xD8, 0x7D]
        
        # 振动
        self.vibration_enabled = False
        self.vibrator_report = random.choice(self.VIBRATOR_BYTES)
        
        # IMU 传感器
        self.imu_enabled = False
        
        # 控制器颜色
        self.colour_body = colour_body or [0x82] * 3
        self.colour_buttons = colour_buttons or [0x0F] * 3
        
        logger.info(f"初始化 Switch 协议: {controller_type}")
    
    def set_empty_report(self):
        """设置空报告"""
        empty_report = [0] * self.report_size
        empty_report[0] = 0xA1  # 输入报告 ID
        
        self.report = empty_report
    
    def get_report(self) -> bytes:
        """
        获取当前报告
        
        Returns:
            bytes: 报告数据
        """
        report = bytes(self.report)
        # 清空报告以备下次使用
        self.set_empty_report()
        return report
    
    def process_commands(self, data: bytes):
        """
        处理 Switch 命令
        
        Args:
            data: 接收到的数据
        """
        if not data:
            self.set_full_input_report()
            return
        
        # 解析消息
        message = self._parse_message(data)
        
        # 根据响应类型处理
        if message["response"] == SwitchResponses.REQUEST_DEVICE_INFO:
            self.device_info_queried = True
            self.set_subcommand_reply()
            self.set_device_info()
        
        elif message["response"] == SwitchResponses.SET_SHIPMENT:
            self.set_subcommand_reply()
            self.set_shipment()
        
        elif message["response"] == SwitchResponses.ENABLE_VIBRATION:
            self.set_subcommand_reply()
            self.enable_vibration()
        
        elif message["response"] == SwitchResponses.SET_PLAYER:
            self.set_subcommand_reply()
            self.set_player_lights(message["data"])
        
        # 未知或无效命令
        elif message["response"] in [
            SwitchResponses.UNKNOWN_SUBCOMMAND,
            SwitchResponses.NO_DATA,
            SwitchResponses.TOO_SHORT,
            SwitchResponses.MALFORMED
        ]:
            self.set_full_input_report()
        
        else:
            logger.warning(f"未处理的响应类型: {message['response']}")
            self.set_full_input_report()
    
    def _parse_message(self, data: bytes) -> Dict[str, Any]:
        """
        解析 Switch 消息
        
        Args:
            data: 原始数据
            
        Returns:
            Dict: 解析后的消息
        """
        if not data:
            return {"response": SwitchResponses.NO_DATA}
        
        if len(data) < 10:
            return {"response": SwitchResponses.TOO_SHORT}
        
        try:
            # 解析子命令
            subcommand = data[11] if len(data) > 11 else None
            
            # 映射子命令到响应类型
            subcommand_map = {
                0x02: SwitchResponses.REQUEST_DEVICE_INFO,
                0x08: SwitchResponses.SET_SHIPMENT,
                0x10: SwitchResponses.SPI_READ,
                0x03: SwitchResponses.SET_MODE,
                0x04: SwitchResponses.TRIGGER_BUTTONS,
                0x40: SwitchResponses.TOGGLE_IMU,
                0x48: SwitchResponses.ENABLE_VIBRATION,
                0x30: SwitchResponses.SET_PLAYER,
                0x22: SwitchResponses.SET_NFC_IR_STATE,
                0x21: SwitchResponses.SET_NFC_IR_CONFIG,
            }
            
            if subcommand in subcommand_map:
                return {
                    "response": subcommand_map[subcommand],
                    "subcommand": subcommand,
                    "data": data[12:] if len(data) > 12 else b''
                }
            else:
                return {"response": SwitchResponses.UNKNOWN_SUBCOMMAND}
                
        except Exception as e:
            logger.error(f"解析消息失败: {e}")
            return {"response": SwitchResponses.MALFORMED}
    
    def set_subcommand_reply(self):
        """设置子命令回复"""
        # 输入报告 ID
        self.report[1] = 0x21
        
        # 更新振动字节
        self.vibrator_report = random.choice(self.VIBRATOR_BYTES)
        
        self.set_standard_input_report()
    
    def set_full_input_report(self):
        """设置完整输入报告"""
        # 标准输入报告 ID
        self.report[1] = 0x30
        self.set_standard_input_report()
        # self.set_imu_data()  # 暂时省略 IMU 数据
    
    def set_standard_input_report(self):
        """设置标准输入报告"""
        self._set_timer()
        
        if self.device_info_queried:
            self.report[3] = self.battery_level + self.connection_info
            
            self.report[4] = self.button_status[0]
            self.report[5] = self.button_status[1]
            self.report[6] = self.button_status[2]
            
            self.report[7] = self.left_stick_centre[0]
            self.report[8] = self.left_stick_centre[1]
            self.report[9] = self.left_stick_centre[2]
            
            self.report[10] = self.right_stick_centre[0]
            self.report[11] = self.right_stick_centre[1]
            self.report[12] = self.right_stick_centre[2]
            
            self.report[13] = self.vibrator_report
    
    def _set_timer(self):
        """设置计时器"""
        if not self.timestamp:
            self.timestamp = time.perf_counter()
            self.report[2] = 0x00
            return
        
        # 计算经过的时间（毫秒）
        now = time.perf_counter()
        delta_t = (now - self.timestamp) * 1000
        
        # 计算计时器滴答（Joy-Con 使用 4.96ms 作为滴答率）
        elapsed_ticks = int(delta_t * 4)
        self.timer = (self.timer + elapsed_ticks) & 0xFF
        
        self.report[2] = self.timer
        self.timestamp = now
    
    def set_device_info(self):
        """设置设备信息回复"""
        # ACK 回复
        self.report[15] = 0x82
        
        # 固件版本
        self.report[19] = 0x03
        
        # 设备类型
        self.report[20] = self.CONTROLLER_INFO[self.controller_type]["id"]
        
        # 未知字节
        self.report[21] = 0x02
        
        # MAC 地址
        mac_bytes = self._parse_mac_address(self.bt_address)
        for i, byte in enumerate(mac_bytes):
            self.report[22 + i] = byte
        
        # 控制器颜色
        for i, colour in enumerate(self.colour_body):
            self.report[28 + i] = colour
        
        for i, colour in enumerate(self.colour_buttons):
            self.report[31 + i] = colour
    
    def set_shipment(self):
        """设置出货信息回复"""
        # ACK 回复
        self.report[15] = 0x80
    
    def enable_vibration(self):
        """启用振动回复"""
        self.vibration_enabled = True
        # ACK 回复
        self.report[15] = 0x83
    
    def set_player_lights(self, data: bytes):
        """设置玩家指示灯"""
        if len(data) > 0:
            player_byte = data[0]
            # 解析玩家编号（位 0-3）
            self.player_number = player_byte & 0x0F
        
        # ACK 回复
        self.report[15] = 0x80
    
    def _parse_mac_address(self, mac_str: str) -> List[int]:
        """
        解析 MAC 地址字符串为字节列表
        
        Args:
            mac_str: MAC 地址字符串 (如 "00:11:22:33:44:55")
            
        Returns:
            List[int]: MAC 地址字节列表
        """
        if not mac_str:
            return [0x00] * 6
        
        try:
            # 移除分隔符并转换为整数
            mac_clean = mac_str.replace(':', '').replace('-', '').replace('.', '')
            if len(mac_clean) != 12:
                return [0x00] * 6
            
            # 每2个字符转换为一个字节
            mac_bytes = []
            for i in range(0, 12, 2):
                byte_str = mac_clean[i:i+2]
                mac_bytes.append(int(byte_str, 16))
            
            return mac_bytes
            
        except Exception as e:
            logger.error(f"解析 MAC 地址失败: {e}")
            return [0x00] * 6
    
    def set_button_input(self, button_byte: int, position: int):
        """
        设置按钮输入
        
        Args:
            button_byte: 按钮字节值
            position: 位置 (0: upper, 1: shared, 2: lower)
        """
        if 0 <= position <= 2:
            self.button_status[position] = button_byte
    
    def set_stick_input(self, stick_data: List[int], is_left: bool = True):
        """
        设置摇杆输入
        
        Args:
            stick_data: 摇杆数据 [byte1, byte2, byte3]
            is_left: 是否是左摇杆
        """
        if len(stick_data) != 3:
            return
        
        if is_left:
            self.left_stick_centre = stick_data.copy()
        else:
            self.right_stick_centre = stick_data.copy()
    
    def create_simple_input_report(self, buttons: Dict[str, bool] = None,
                                  left_stick: Tuple[int, int] = (0, 0),
                                  right_stick: Tuple[int, int] = (0, 0)) -> bytes:
        """
        创建简单的输入报告（简化版）
        
        Args:
            buttons: 按钮状态字典
            left_stick: 左摇杆位置 (x, y)
            right_stick: 右摇杆位置 (x, y)
            
        Returns:
            bytes: 输入报告数据
        """
        # 设置标准输入报告
        self.set_full_input_report()
        
        # 设置按钮状态
        if buttons:
            # 这里需要将按钮字典转换为字节
            # 简化实现，实际需要完整的按钮映射
            pass
        
        # 设置摇杆位置
        # 将 -127..127 映射到摇杆字节
        left_x, left_y = left_stick
        right_x, right_y = right_stick
        
        # 获取报告
        return self.get_report()
    
    def reset(self):
        """重置协议状态"""
        self.set_empty_report()
        self.device_info_queried = False
        self.timer = 0
        self.timestamp = None
        self.button_status = [0x00] * 3
        self.vibration_enabled = False
        self.imu_enabled = False
        
        logger.info("协议状态已重置")