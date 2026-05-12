# 更新日志

所有 notable changes 到这个项目将记录在这个文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
并且这个项目遵循 [语义化版本](https://semver.org/spec/v2.0.0.html)。

## [0.1.0] - 2026-05-12

### 新增
- 初始版本发布
- CoreBluetooth HID 设备模拟实现
- 完整的 Switch Pro Controller 协议支持
- 按钮输入支持 (A, B, X, Y, L, R, ZL, ZR, MINUS, PLUS, HOME, CAPTURE)
- 摇杆控制支持 (左/右摇杆)
- 方向键支持 (DPAD_UP, DPAD_DOWN, DPAD_LEFT, DPAD_RIGHT)
- 命令行界面 (CLI) 工具
- Python API 接口
- 完整的项目文档
- 安装脚本和依赖管理
- 测试套件和示例代码

### 技术特性
- 基于 macOS CoreBluetooth 框架
- 支持 HID over GATT 协议
- 异步架构设计
- 模块化代码结构
- 详细的错误处理和日志记录

### 文档
- README.md - 项目介绍和使用说明
- ARCHITECTURE.md - 技术架构设计
- PROJECT_STATUS.md - 项目状态报告
- CONTRIBUTING.md - 贡献指南
- 多个使用示例和演示脚本

### 已知限制
- 需要实际 Switch 设备进行完整测试
- 需要 macOS 蓝牙权限
- 部分高级功能 (振动、NFC) 待实现

## 待实现功能

### 计划中的功能
- 图形用户界面 (GUI)
- 宏录制和回放功能
- 多控制器支持
- 振动反馈支持
- NFC/IR 相机模拟
- 陀螺仪和加速度计支持
- 跨平台支持 (Linux/Windows)

### 改进计划
- 性能优化和延迟改进
- 连接稳定性增强
- 错误恢复机制
- 配置管理系统
- 自动化测试套件

## 版本规划

### v0.2.0 (计划中)
- 图形界面支持
- 宏录制功能
- 配置文件管理
- 连接稳定性改进

### v0.3.0 (计划中)
- 多控制器支持
- 振动反馈
- 性能优化

### v1.0.0 (稳定版)
- 所有核心功能稳定
- 完整的文档
- 生产环境可用
- 长期支持

## 贡献者

- 代码大师 (@coder) - 初始版本和核心实现

## 致谢

感谢以下项目和技术的启发：
- NXBT (Linux 版本)
- macOS CoreBluetooth 框架
- PyObjC 项目
- Switch 协议分析社区

---

*此更新日志将随着项目发展而更新。*