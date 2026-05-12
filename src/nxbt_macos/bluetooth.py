"""
CoreBluetooth 封装层
提供 macOS 蓝牙 HID 设备的核心功能
"""

import asyncio
import logging
import time
from enum import Enum
from typing import Optional, Dict, Any, List, Callable

logger = logging.getLogger(__name__)

class BluetoothState(Enum):
    """蓝牙状态枚举"""
    UNKNOWN = 0
    RESETTING = 1
    UNSUPPORTED = 2
    UNAUTHORIZED = 3
    POWERED_OFF = 4
    POWERED_ON = 5
    
    def __str__(self):
        state_names = {
            0: "未知",
            1: "重置中",
            2: "不支持",
            3: "未授权",
            4: "关闭",
            5: "开启"
        }
        return state_names.get(self.value, f"未知({self.value})")

class BluetoothHIDDevice:
    """
    CoreBluetooth HID 设备封装类
    
    提供创建、广告、连接和发送 HID 报告的功能。
    """
    
    # HID 服务 UUIDs
    HID_SERVICE_UUID = "1812"  # HID Service
    HID_INFO_UUID = "2A4A"     # HID Information
    REPORT_MAP_UUID = "2A4B"   # HID Report Map
    HID_CONTROL_UUID = "2A4C"  # HID Control Point
    REPORT_UUID = "2A4D"       # Report
    PROTOCOL_MODE_UUID = "2A4E" # Protocol Mode
    
    def __init__(
        self,
        device_name: str = "Nintendo Switch Controller",
        vendor_id: int = 0x057E,  # Nintendo
        product_id: int = 0x2009,  # Pro Controller
        version: int = 0x0100,     # Version 1.0
    ):
        """
        初始化蓝牙 HID 设备
        
        Args:
            device_name: 设备名称
            vendor_id: 厂商 ID (默认: Nintendo)
            product_id: 产品 ID (默认: Pro Controller)
            version: 版本号
        """
        self.device_name = device_name
        self.vendor_id = vendor_id
        self.product_id = product_id
        self.version = version
        
        # CoreBluetooth 对象
        self.peripheral_manager = None
        self.central_manager = None
        
        # 状态
        self.state = BluetoothState.UNKNOWN
        self.is_advertising = False
        self.is_connected = False
        
        # 服务
        self.hid_service = None
        self.characteristics = {}
        
        # 回调函数
        self.state_change_callback = None
        self.connection_callback = None
        self.input_callback = None
        
        # 事件循环
        self._loop = None
        self._setup_task = None
        
        logger.info(f"初始化蓝牙 HID 设备: {device_name}")
    
    async def setup(self) -> bool:
        """
        设置蓝牙设备
        
        Returns:
            bool: 设置是否成功
        """
        logger.info("开始设置蓝牙设备...")
        
        try:
            import CoreBluetooth
            import Foundation
            
            # 创建外设管理器
            self.peripheral_manager = CoreBluetooth.CBPeripheralManager.alloc().initWithDelegate_queue_(
                self._create_peripheral_delegate(), None
            )
            
            if not self.peripheral_manager:
                logger.error("无法创建外设管理器")
                return False
            
            logger.info("外设管理器创建成功")
            
            # 等待蓝牙状态更新
            await self._wait_for_bluetooth_state()
            
            if self.state != BluetoothState.POWERED_ON:
                logger.error(f"蓝牙状态异常: {self.state}")
                return False
            
            logger.info("蓝牙设备设置成功")
            return True
            
        except ImportError as e:
            logger.error(f"无法导入 CoreBluetooth: {e}")
            return False
        except Exception as e:
            logger.error(f"设置蓝牙设备失败: {e}")
            return False
    
    def _create_peripheral_delegate(self):
        """创建外设管理器代理"""
        class PeripheralManagerDelegate:
            def __init__(self, device):
                self.device = device
            
            def peripheralManagerDidUpdateState_(self, peripheral):
                """蓝牙状态更新"""
                state = BluetoothState(peripheral.state())
                self.device.state = state
                logger.info(f"蓝牙状态更新: {state}")
                
                # 调用状态变化回调
                if self.device.state_change_callback:
                    self.device.state_change_callback(state)
            
            def peripheralManagerDidStartAdvertising_error_(self, peripheral, error):
                """广告开始回调"""
                if error:
                    logger.error(f"广告错误: {error}")
                else:
                    logger.info("广告成功启动")
                    self.device.is_advertising = True
            
            def peripheralManager_didAddService_error_(self, peripheral, service, error):
                """服务添加回调"""
                if error:
                    logger.error(f"添加服务错误: {error}")
                else:
                    logger.info(f"服务添加成功: {service.UUID()}")
            
            def peripheralManager_central_didSubscribeToCharacteristic_(self, peripheral, central, characteristic):
                """订阅特征回调"""
                logger.info(f"中央设备订阅特征: {characteristic.UUID()}")
                self.device.is_connected = True
                
                # 调用连接回调
                if self.device.connection_callback:
                    self.device.connection_callback(True, central)
            
            def peripheralManager_central_didUnsubscribeFromCharacteristic_(self, peripheral, central, characteristic):
                """取消订阅回调"""
                logger.info(f"中央设备取消订阅: {characteristic.UUID()}")
                self.device.is_connected = False
                
                # 调用连接回调
                if self.device.connection_callback:
                    self.device.connection_callback(False, central)
            
            def peripheralManager_didReceiveReadRequest_(self, peripheral, request):
                """读取请求回调"""
                logger.debug(f"收到读取请求: {request.characteristic().UUID()}")
                # 这里需要处理实际的读取请求
            
            def peripheralManager_didReceiveWriteRequests_(self, peripheral, requests):
                """写入请求回调"""
                for request in requests:
                    logger.debug(f"收到写入请求: {request.characteristic().UUID()}")
                    # 这里需要处理实际的写入请求
                    
                    # 调用输入回调
                    if self.device.input_callback:
                        self.device.input_callback(request.characteristic().UUID(), request.value())
        
        return PeripheralManagerDelegate(self)
    
    async def _wait_for_bluetooth_state(self, timeout: float = 10.0) -> bool:
        """
        等待蓝牙状态更新
        
        Args:
            timeout: 超时时间（秒）
            
        Returns:
            bool: 是否成功等到 POWERED_ON 状态
        """
        logger.info("等待蓝牙状态更新...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.peripheral_manager:
                current_state = self.peripheral_manager.state()
                self.state = BluetoothState(current_state)
                
                if current_state == 5:  # POWERED_ON
                    logger.info("蓝牙已开启")
                    return True
                elif current_state in [2, 3]:  # 不支持或未授权
                    logger.error(f"蓝牙状态错误: {self.state}")
                    return False
            
            await asyncio.sleep(0.1)
        
        logger.warning("等待蓝牙状态超时")
        return False
    
    async def create_hid_service(self) -> bool:
        """
        创建 HID 服务
        
        Returns:
            bool: 是否创建成功
        """
        logger.info("创建 HID 服务...")
        
        try:
            import CoreBluetooth
            import Foundation
            
            # 创建 HID 服务 UUID
            hid_service_uuid = CoreBluetooth.CBUUID.UUIDWithString_(self.HID_SERVICE_UUID)
            
            # 创建服务
            self.hid_service = CoreBluetooth.CBMutableService.alloc().initWithType_primary_(
                hid_service_uuid, True
            )
            
            if not self.hid_service:
                logger.error("无法创建 HID 服务")
                return False
            
            # 创建特征列表
            characteristics = []
            
            # 1. HID 信息特征
            hid_info_uuid = CoreBluetooth.CBUUID.UUIDWithString_(self.HID_INFO_UUID)
            hid_info_data = Foundation.NSData.dataWithBytes_length_(
                bytes([0x01, 0x01, 0x00, 0x02]), 4  # 版本 1.1，标志位
            )
            
            hid_info_char = CoreBluetooth.CBMutableCharacteristic.alloc().initWithType_properties_value_permissions_(
                hid_info_uuid,
                CoreBluetooth.CBCharacteristicPropertyRead,
                hid_info_data,
                CoreBluetooth.CBAttributePermissionsReadable
            )
            characteristics.append(hid_info_char)
            self.characteristics["hid_info"] = hid_info_char
            
            # 2. 报告特征（输入）
            report_uuid = CoreBluetooth.CBUUID.UUIDWithString_(self.REPORT_UUID)
            report_char = CoreBluetooth.CBMutableCharacteristic.alloc().initWithType_properties_value_permissions_(
                report_uuid,
                CoreBluetooth.CBCharacteristicPropertyRead | CoreBluetooth.CBCharacteristicPropertyNotify,
                None,
                CoreBluetooth.CBAttributePermissionsReadable
            )
            characteristics.append(report_char)
            self.characteristics["report"] = report_char
            
            # 3. 协议模式特征
            protocol_mode_uuid = CoreBluetooth.CBUUID.UUIDWithString_(self.PROTOCOL_MODE_UUID)
            protocol_mode_data = Foundation.NSData.dataWithBytes_length_(bytes([0x01]), 1)  # 报告模式
            
            protocol_mode_char = CoreBluetooth.CBMutableCharacteristic.alloc().initWithType_properties_value_permissions_(
                protocol_mode_uuid,
                CoreBluetooth.CBCharacteristicPropertyRead | CoreBluetooth.CBCharacteristicPropertyWriteWithoutResponse,
                protocol_mode_data,
                CoreBluetooth.CBAttributePermissionsReadable | CoreBluetooth.CBAttributePermissionsWriteable
            )
            characteristics.append(protocol_mode_char)
            self.characteristics["protocol_mode"] = protocol_mode_char
            
            # 设置特征
            self.hid_service.setCharacteristics_(characteristics)
            
            logger.info(f"HID 服务创建成功，包含 {len(characteristics)} 个特征")
            return True
            
        except Exception as e:
            logger.error(f"创建 HID 服务失败: {e}")
            return False
    
    async def start_advertising(self) -> bool:
        """
        开始广告
        
        Returns:
            bool: 是否成功开始广告
        """
        if not self.peripheral_manager or not self.hid_service:
            logger.error("蓝牙设备或 HID 服务未初始化")
            return False
        
        logger.info("开始蓝牙广告...")
        
        try:
            import CoreBluetooth
            
            # 添加服务
            self.peripheral_manager.addService_(self.hid_service)
            
            # 创建广告数据
            advertisement_data = {
                CoreBluetooth.CBAdvertisementDataLocalNameKey: self.device_name,
                CoreBluetooth.CBAdvertisementDataServiceUUIDsKey: [self.hid_service.UUID()],
            }
            
            # 开始广告
            self.peripheral_manager.startAdvertising_(advertisement_data)
            
            logger.info(f"广告开始: {self.device_name}")
            return True
            
        except Exception as e:
            logger.error(f"开始广告失败: {e}")
            return False
    
    async def stop_advertising(self):
        """停止广告"""
        if self.is_advertising and self.peripheral_manager:
            self.peripheral_manager.stopAdvertising()
            self.is_advertising = False
            logger.info("广告已停止")
    
    async def send_input_report(self, report_data: bytes) -> bool:
        """
        发送输入报告
        
        Args:
            report_data: HID 报告数据
            
        Returns:
            bool: 是否发送成功
        """
        if not self.is_connected or "report" not in self.characteristics:
            logger.warning("设备未连接或报告特征不可用")
            return False
        
        try:
            import Foundation
            
            # 更新特征值
            report_char = self.characteristics["report"]
            data = Foundation.NSData.dataWithBytes_length_(report_data, len(report_data))
            
            # 这里需要实现实际的报告发送逻辑
            # 注意：CoreBluetooth 需要特定的方式更新和通知特征值
            
            logger.debug(f"发送输入报告: {len(report_data)} 字节")
            return True
            
        except Exception as e:
            logger.error(f"发送输入报告失败: {e}")
            return False
    
    async def cleanup(self):
        """清理资源"""
        logger.info("清理蓝牙设备资源...")
        
        await self.stop_advertising()
        
        if self.peripheral_manager:
            # 这里需要适当的清理
            pass
        
        logger.info("蓝牙设备资源已清理")
    
    def set_state_change_callback(self, callback: Callable[[BluetoothState], None]):
        """设置状态变化回调"""
        self.state_change_callback = callback
    
    def set_connection_callback(self, callback: Callable[[bool, Any], None]):
        """设置连接状态回调"""
        self.connection_callback = callback
    
    def set_input_callback(self, callback: Callable[[str, bytes], None]):
        """设置输入回调"""
        self.input_callback = callback
    
    def get_state(self) -> BluetoothState:
        """获取当前蓝牙状态"""
        return self.state
    
    def is_powered_on(self) -> bool:
        """检查蓝牙是否开启"""
        return self.state == BluetoothState.POWERED_ON
    
    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self.is_connected
    
    def is_advertising(self) -> bool:
        """检查是否在广告中"""
        return self.is_advertising