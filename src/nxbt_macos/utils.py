"""
工具函数
提供各种辅助功能
"""

import asyncio
import logging
import time
import sys
import platform
import subprocess
from typing import Dict, List, Optional, Any, Callable
from pathlib import Path

logger = logging.getLogger(__name__)

def get_system_info() -> Dict[str, Any]:
    """
    获取系统信息
    
    Returns:
        Dict: 系统信息
    """
    info = {
        "system": platform.system(),
        "version": platform.mac_ver()[0],
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
    }
    
    # macOS 特定信息
    if info["system"] == "Darwin":
        try:
            # 获取 macOS 版本详细信息
            result = subprocess.run(
                ["sw_vers"],
                capture_output=True,
                text=True,
                timeout=2
            )
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if "ProductName:" in line:
                        info["product_name"] = line.split(":")[1].strip()
                    elif "ProductVersion:" in line:
                        info["product_version"] = line.split(":")[1].strip()
                    elif "BuildVersion:" in line:
                        info["build_version"] = line.split(":")[1].strip()
        except:
            pass
    
    return info

def check_bluetooth_permissions() -> bool:
    """
    检查蓝牙权限
    
    Returns:
        bool: 是否有蓝牙权限
    """
    if platform.system() != "Darwin":
        logger.warning("非 macOS 系统，跳过权限检查")
        return True
    
    try:
        # 检查蓝牙服务状态
        result = subprocess.run(
            ["system_profiler", "SPBluetoothDataType"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            # 检查是否有权限错误
            output = result.stdout.lower()
            if "unauthorized" in output or "denied" in output:
                logger.warning("蓝牙权限可能被拒绝")
                return False
            return True
        else:
            logger.warning("无法检查蓝牙权限")
            return False
            
    except subprocess.TimeoutExpired:
        logger.warning("检查蓝牙权限超时")
        return False
    except Exception as e:
        logger.error(f"检查蓝牙权限失败: {e}")
        return False

def check_pyobjc_installation() -> bool:
    """
    检查 PyObjC 安装
    
    Returns:
        bool: PyObjC 是否安装正确
    """
    try:
        import objc
        import CoreBluetooth
        import Foundation
        
        # 检查版本
        objc_version = getattr(objc, "__version__", "未知")
        logger.info(f"PyObjC 版本: {objc_version}")
        
        # 检查关键框架
        required_modules = [
            ("CoreBluetooth", CoreBluetooth),
            ("Foundation", Foundation),
        ]
        
        for name, module in required_modules:
            if module:
                logger.debug(f"{name} 模块可用")
            else:
                logger.error(f"{name} 模块不可用")
                return False
        
        return True
        
    except ImportError as e:
        logger.error(f"PyObjC 导入失败: {e}")
        return False
    except Exception as e:
        logger.error(f"检查 PyObjC 失败: {e}")
        return False

async def async_retry(
    func: Callable,
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """
    异步重试装饰器
    
    Args:
        func: 要重试的函数
        max_retries: 最大重试次数
        delay: 初始延迟（秒）
        backoff: 退避因子
        exceptions: 要捕获的异常类型
        
    Returns:
        函数结果
    """
    retries = 0
    current_delay = delay
    
    while retries < max_retries:
        try:
            return await func()
        except exceptions as e:
            retries += 1
            if retries == max_retries:
                logger.error(f"操作失败，已达到最大重试次数 ({max_retries}): {e}")
                raise
            
            logger.warning(f"操作失败，{current_delay}秒后重试 ({retries}/{max_retries}): {e}")
            await asyncio.sleep(current_delay)
            current_delay *= backoff
    
    raise RuntimeError("重试逻辑错误")

def create_mac_address() -> str:
    """
    创建虚拟 MAC 地址
    
    Returns:
        str: MAC 地址字符串
    """
    import random
    
    # 生成随机的 MAC 地址（本地管理的、单播）
    # 第一个字节的 LSB 为 1 表示本地管理
    mac_bytes = [random.randint(0x00, 0xFF) for _ in range(6)]
    mac_bytes[0] = (mac_bytes[0] & 0xFE) | 0x02  # 设置为本地管理、单播
    
    # 格式化为字符串
    mac_str = ":".join(f"{b:02x}" for b in mac_bytes)
    return mac_str.upper()

def validate_mac_address(mac_str: str) -> bool:
    """
    验证 MAC 地址格式
    
    Args:
        mac_str: MAC 地址字符串
        
    Returns:
        bool: 是否有效
    """
    import re
    
    # 支持的格式: 00:11:22:33:44:55, 00-11-22-33-44-55, 001122334455
    patterns = [
        r'^([0-9A-Fa-f]{2}[:]){5}([0-9A-Fa-f]{2})$',  # 冒号分隔
        r'^([0-9A-Fa-f]{2}[-]){5}([0-9A-Fa-f]{2})$',  # 短横线分隔
        r'^([0-9A-Fa-f]{12})$',  # 无分隔符
    ]
    
    for pattern in patterns:
        if re.match(pattern, mac_str):
            return True
    
    return False

def format_duration(seconds: float) -> str:
    """
    格式化持续时间
    
    Args:
        seconds: 秒数
        
    Returns:
        str: 格式化后的时间
    """
    if seconds < 1:
        return f"{seconds*1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.0f}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"

class Timer:
    """计时器类"""
    
    def __init__(self, name: str = "操作"):
        self.name = name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        logger.info(f"开始 {self.name}...")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.perf_counter()
        duration = self.end_time - self.start_time
        logger.info(f"{self.name} 完成，耗时 {format_duration(duration)}")
    
    async def __aenter__(self):
        self.start_time = time.perf_counter()
        logger.info(f"开始 {self.name}...")
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.perf_counter()
        duration = self.end_time - self.start_time
        logger.info(f"{self.name} 完成，耗时 {format_duration(duration)}")
    
    def elapsed(self) -> float:
        """获取经过的时间（秒）"""
        if self.start_time is None:
            return 0.0
        if self.end_time is None:
            return time.perf_counter() - self.start_time
        return self.end_time - self.start_time

class AsyncQueue:
    """异步队列包装器"""
    
    def __init__(self, maxsize: int = 0):
        self.queue = asyncio.Queue(maxsize=maxsize)
    
    async def put(self, item: Any):
        """放入项目"""
        await self.queue.put(item)
    
    async def get(self) -> Any:
        """获取项目"""
        return await self.queue.get()
    
    def task_done(self):
        """标记任务完成"""
        self.queue.task_done()
    
    async def join(self):
        """等待所有任务完成"""
        await self.queue.join()
    
    def qsize(self) -> int:
        """队列大小"""
        return self.queue.qsize()
    
    def empty(self) -> bool:
        """是否为空"""
        return self.queue.empty()
    
    def full(self) -> bool:
        """是否已满"""
        return self.queue.full()

def setup_logging(level: str = "INFO", log_file: Optional[str] = None):
    """
    设置日志配置
    
    Args:
        level: 日志级别
        log_file: 日志文件路径
    """
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    handlers = []
    
    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    handlers.append(console_handler)
    
    # 文件处理器
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(log_level)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        handlers.append(file_handler)
    
    # 配置根日志器
    logging.basicConfig(
        level=log_level,
        handlers=handlers
    )
    
    # 减少第三方库的日志噪音
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    logging.getLogger("objc").setLevel(logging.WARNING)

def get_resource_path(relative_path: str) -> Path:
    """
    获取资源文件路径
    
    Args:
        relative_path: 相对路径
        
    Returns:
        Path: 绝对路径
    """
    # 首先尝试当前工作目录
    current_dir = Path.cwd()
    resource_path = current_dir / relative_path
    
    if resource_path.exists():
        return resource_path
    
    # 然后尝试模块目录
    module_dir = Path(__file__).parent
    resource_path = module_dir / relative_path
    
    if resource_path.exists():
        return resource_path
    
    # 最后尝试用户主目录
    home_dir = Path.home()
    resource_path = home_dir / ".nxbt_macos" / relative_path
    
    # 确保目录存在
    resource_path.parent.mkdir(parents=True, exist_ok=True)
    
    return resource_path

def save_config(config: Dict[str, Any], config_name: str = "config.json"):
    """
    保存配置
    
    Args:
        config: 配置字典
        config_name: 配置文件名
    """
    import json
    
    config_path = get_resource_path(config_name)
    
    try:
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        logger.info(f"配置已保存到: {config_path}")
    except Exception as e:
        logger.error(f"保存配置失败: {e}")

def load_config(config_name: str = "config.json") -> Dict[str, Any]:
    """
    加载配置
    
    Args:
        config_name: 配置文件名
        
    Returns:
        Dict: 配置字典
    """
    import json
    
    config_path = get_resource_path(config_name)
    
    try:
        if config_path.exists():
            with open(config_path, 'r') as f:
                config = json.load(f)
            logger.info(f"配置已从 {config_path} 加载")
            return config
        else:
            logger.info(f"配置文件不存在: {config_path}")
            return {}
    except Exception as e:
        logger.error(f"加载配置失败: {e}")
        return {}

def print_banner():
    """打印项目横幅"""
    banner = """
    ╔══════════════════════════════════════════════╗
    ║         NXBT for macOS v0.1.0                ║
    ║    macOS 专用的 Switch 蓝牙控制器            ║
    ╚══════════════════════════════════════════════╝
    """
    print(banner)