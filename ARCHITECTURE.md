# NXBT for macOS 架构设计

## 🏗️ 整体架构

### 分层设计
```
┌─────────────────────────────────────────┐
│           应用层 (Application)           │
│  • GUI界面 (PyQt6/SwiftUI)              │
│  • 命令行工具 (CLI)                      │
│  • Web界面 (WebSocket)                  │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│          服务层 (Service Layer)          │
│  • 控制器管理 (Controller Manager)       │
│  • 宏录制与回放 (Macro Engine)           │
│  • 配置管理 (Configuration)             │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│       协议层 (Protocol Layer)            │
│  • Switch蓝牙协议 (Switch Protocol)     │
│  • HID报告解析 (HID Report Parser)      │
│  • 数据包编码/解码 (Packet Codec)       │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│       平台适配层 (Platform Adapter)      │
│  • macOS蓝牙适配 (macOS Bluetooth)      │
│  • macOS HID适配 (macOS HID)            │
│  • 权限管理 (Permission Manager)        │
└─────────────────────────────────────────┘
┌─────────────────────────────────────────┐
│          原生层 (Native Layer)           │
│  • IOBluetooth (macOS蓝牙框架)          │
│  • IOKit (HID设备模拟)                  │
│  • CoreBluetooth (BLE HID)              │
└─────────────────────────────────────────┘
```

## 🔧 核心模块设计

### 1. macOS 蓝牙适配器 (macos_bluetooth.py)
```python
class macOSBluetoothAdapter:
    """macOS 蓝牙适配器"""
    
    def __init__(self):
        self.controller = None
        self.delegate = None
        
    def setup(self):
        """初始化蓝牙适配器"""
        
    def advertise_as_controller(self, controller_type):
        """广告为Switch控制器"""
        
    def connect_to_switch(self, switch_address):
        """连接到Switch"""
        
    def send_hid_report(self, report_data):
        """发送HID报告"""
        
    def receive_hid_report(self):
        """接收HID报告"""
```

### 2. macOS HID 设备模拟器 (macos_hid.py)
```python
class macOSHIDDevice:
    """macOS HID设备模拟"""
    
    def __init__(self, device_type="gamepad"):
        self.device_type = device_type
        self.hid_manager = None
        
    def create_virtual_device(self, descriptor):
        """创建虚拟HID设备"""
        
    def send_input_report(self, report):
        """发送输入报告"""
        
    def get_device_properties(self):
        """获取设备属性"""
        
    def destroy_device(self):
        """销毁虚拟设备"""
```

### 3. Switch 协议处理器 (switch_protocol.py)
```python
class SwitchProtocolHandler:
    """Switch蓝牙协议处理器"""
    
    def __init__(self, controller_type):
        self.controller_type = controller_type
        self.protocol = None
        
    def handle_subcommand(self, subcommand, data):
        """处理子命令"""
        
    def generate_report(self, button_state, stick_state):
        """生成HID报告"""
        
    def parse_report(self, report_data):
        """解析HID报告"""
```

### 4. 控制器管理器 (controller_manager.py)
```python
class ControllerManager:
    """控制器管理器"""
    
    def __init__(self):
        self.controllers = {}
        self.active_controller = None
        
    def create_controller(self, controller_type, **kwargs):
        """创建控制器"""
        
    def connect_controller(self, controller_id, switch_address):
        """连接控制器"""
        
    def send_input(self, controller_id, button, value):
        """发送输入"""
        
    def disconnect_controller(self, controller_id):
        """断开控制器"""
```

## 🔄 数据流

### 连接流程
```
1. 用户请求创建控制器
   ↓
2. 初始化macOS蓝牙适配器
   ↓
3. 创建虚拟HID设备
   ↓
4. 广告为Switch控制器
   ↓
5. Switch发起连接
   ↓
6. 建立L2CAP通道
   ↓
7. 开始HID报告交换
```

### 输入流程
```
1. 用户输入（键盘/鼠标/游戏手柄）
   ↓
2. 转换为Switch按钮状态
   ↓
3. 生成HID报告
   ↓
4. 通过L2CAP通道发送
   ↓
5. Switch接收并处理
```

### 输出流程
```
1. Switch发送HID报告
   ↓
2. 通过L2CAP通道接收
   ↓
3. 解析报告数据
   ↓
4. 更新控制器状态
   ↓
5. 通知应用程序
```

## 🎮 控制器类型支持

### 支持的控制器类型
1. **Pro Controller** (标准专业手柄)
   - 完整的按钮和摇杆支持
   - 震动反馈
   - 陀螺仪/加速度计

2. **Joy-Con (L/R)** (左右Joy-Con)
   - 分离式控制
   - 体感控制
   - HD震动

3. **NES/SNES Controller** (经典手柄)
   - 复古游戏支持
   - 简化控制

### 控制器属性
```python
CONTROLLER_PROPERTIES = {
    "PRO_CONTROLLER": {
        "buttons": ["A", "B", "X", "Y", "L", "R", "ZL", "ZR", 
                   "MINUS", "PLUS", "L_STICK", "R_STICK", 
                   "HOME", "CAPTURE"],
        "sticks": ["LEFT", "RIGHT"],
        "sensors": ["ACCEL", "GYRO"],
        "vibration": True,
        "nfc": True
    },
    # ... 其他控制器类型
}
```

## 🔐 权限与安全

### 需要的权限
1. **蓝牙权限** - 访问蓝牙服务
2. **辅助功能权限** - 模拟输入设备
3. **输入监控权限** - 监听系统输入
4. **管理员权限** - 安装虚拟设备驱动

### 安全考虑
1. **沙盒限制** - 应用可能需要突破沙盒
2. **隐私保护** - 不收集用户数据
3. **设备安全** - 仅与授权设备连接
4. **数据加密** - 蓝牙通信加密

## 🚀 性能优化

### 延迟优化
1. **直接内存访问** - 减少数据复制
2. **异步I/O** - 非阻塞操作
3. **批量处理** - 合并小数据包
4. **预测输入** - 提前发送输入

### 内存优化
1. **对象池** - 重用对象减少分配
2. **延迟加载** - 按需加载模块
3. **内存映射** - 高效数据访问

### 电池优化
1. **蓝牙低功耗** - 使用BLE模式
2. **睡眠模式** - 空闲时降低功耗
3. **连接优化** - 智能连接管理

## 📱 跨平台兼容性

### 抽象层设计
```python
class BluetoothAdapter(ABC):
    """蓝牙适配器抽象类"""
    
    @abstractmethod
    def setup(self):
        pass
        
    @abstractmethod
    def connect(self, address):
        pass
        
    @abstractmethod
    def send(self, data):
        pass

class macOSBluetoothAdapter(BluetoothAdapter):
    """macOS实现"""
    
class LinuxBluetoothAdapter(BluetoothAdapter):
    """Linux实现（基于BlueZ）"""
```

### 配置管理
```yaml
platform: macos
bluetooth:
  adapter: iobluetooth
  hid: iokit
permissions:
  bluetooth: required
  accessibility: optional
  admin: optional
```

## 🧪 测试策略

### 单元测试
- 协议解析测试
- HID报告生成测试
- 蓝牙适配器测试

### 集成测试
- 完整连接流程测试
- 多控制器测试
- 长时间稳定性测试

### 端到端测试
- 实际Switch连接测试
- 游戏兼容性测试
- 性能基准测试

## 📦 部署方案

### 打包方式
1. **原生应用** - 使用PyInstaller/Py2App
2. **Homebrew Cask** - 方便macOS用户安装
3. **DMG安装包** - 传统macOS安装方式
4. **App Store** - 官方分发（需审核）

### 依赖管理
1. **Python虚拟环境** - 隔离依赖
2. **系统框架** - 使用macOS原生框架
3. **动态加载** - 按需加载模块

## 🔄 升级与维护

### 版本管理
- 语义化版本控制
- 向后兼容性保证
- 迁移路径规划

### 更新机制
- 自动检查更新
- 增量更新支持
- 回滚机制

---

这个架构设计为macOS专用Switch蓝牙控制器提供了完整的解决方案，从底层蓝牙协议到上层应用界面都有详细规划。