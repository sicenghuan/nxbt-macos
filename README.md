# NXBT for macOS

一个专为 macOS 设计的 Nintendo Switch 蓝牙控制器模拟器，基于 CoreBluetooth 框架实现。

## 🎯 项目目标

创建一个原生 macOS 应用，让 Mac 电脑可以作为虚拟的 Switch 控制器连接到 Nintendo Switch 主机。

## 🚀 特性

- 🔹 **原生 macOS 支持** - 无需虚拟机，直接运行
- 🔹 **蓝牙 HID over GATT** - 标准蓝牙协议，兼容性好
- 🔹 **完整控制器模拟** - 支持 Pro Controller 和 Joy-Con
- 🔹 **低延迟** - 优化后的蓝牙通信
- 🔹 **多种控制方式** - 键盘、鼠标、触摸屏、游戏手柄
- 🔹 **宏录制功能** - 动作序列录制和回放

## 🏗️ 项目架构

```
nxbt-macos/
├── src/
│   └── nxbt_macos/
│       ├── __init__.py
│       ├── bluetooth.py      # CoreBluetooth 封装
│       ├── hid.py            # HID 协议实现
│       ├── protocol.py       # Switch 协议（移植 NXBT）
│       ├── controller.py     # 控制器管理
│       ├── cli.py           # 命令行界面
│       └── utils.py          # 工具函数
├── setup.py
├── requirements.txt
├── README.md
└── examples/
    ├── demo.py
    └── simple_test.py
```

## 🔧 技术栈

- **Python 3.9+** - 核心逻辑
- **CoreBluetooth** - macOS 蓝牙框架
- **PyObjC** - Python 调用 macOS 原生 API
- **asyncio** - 异步通信
- **PyQt6** (可选) - 图形界面

## 🚀 快速开始

### 安装
```bash
# 克隆仓库
git clone https://github.com/yourusername/nxbt-macos.git
cd nxbt-macos

# 安装依赖
pip install -e .

# 或者从 PyPI 安装
pip install nxbt-macos
```

### 基本使用
```bash
# 启动控制器
nxbt-macos start

# 指定控制器类型
nxbt-macos start --controller pro

# 显示帮助
nxbt-macos --help
```

### Python API
```python
import asyncio
from nxbt_macos import Controller

async def main():
    # 创建控制器
    controller = Controller(controller_type="pro")
    
    # 连接 Switch
    await controller.connect()
    
    # 发送按钮输入
    await controller.press_button("A")
    
    # 移动摇杆
    await controller.tilt_stick("left", x=100, y=0)
    
    # 断开连接
    await controller.disconnect()

asyncio.run(main())
```

## 📋 开发状态

### ✅ 已完成
- [x] 技术可行性验证
- [x] CoreBluetooth API 测试
- [x] 项目结构设计

### 🔄 进行中
- [ ] CoreBluetooth 封装实现
- [ ] HID 服务创建
- [ ] Switch 协议移植

### 📅 计划中
- [ ] 基本按钮控制
- [ ] 摇杆支持
- [ ] 振动反馈
- [ ] 图形界面
- [ ] 宏录制功能

## 📝 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 💬 支持

- GitHub Issues: 技术问题和功能请求
- Discussions: 功能讨论和用户交流
- Discord: 实时交流和支持