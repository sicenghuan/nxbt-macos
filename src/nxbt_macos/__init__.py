"""
NXBT for macOS - macOS 专用的 Nintendo Switch 蓝牙控制器

核心模块，提供高级 API 接口。
"""

from .bluetooth import BluetoothHIDDevice, BluetoothState
from .controller import Controller, ControllerType
from .protocol import SwitchProtocol
from .hid import HIDReport, HIDDeviceType

__version__ = "0.1.0"
__author__ = "Huan Chen"
__license__ = "MIT"

__all__ = [
    "BluetoothHIDDevice",
    "BluetoothState",
    "Controller",
    "ControllerType",
    "SwitchProtocol",
    "HIDReport",
    "HIDDeviceType",
]

# 版本信息
VERSION_INFO = {
    "version": __version__,
    "author": __author__,
    "license": __license__,
    "description": "macOS 专用的 Nintendo Switch 蓝牙控制器",
}

def get_version():
    """获取版本信息"""
    return __version__

def get_info():
    """获取项目信息"""
    return VERSION_INFO.copy()

# 初始化日志
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
logger.info(f"NXBT for macOS v{__version__} 初始化完成")