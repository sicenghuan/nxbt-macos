# 贡献指南

感谢您对 NXBT for macOS 项目的关注！我们欢迎各种形式的贡献。

## 🚀 如何贡献

### 1. 报告问题
- 使用 GitHub Issues 报告 bug 或提出功能请求
- 在创建 issue 前，请先搜索是否已有类似问题
- 提供详细的复现步骤和环境信息

### 2. 提交代码
1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 3. 改进文档
- 修正拼写错误或语法问题
- 补充缺失的文档
- 改进现有文档的可读性

### 4. 测试帮助
- 测试新功能
- 报告测试结果
- 编写测试用例

## 📋 开发环境设置

### 前提条件
- macOS 10.15+ (Catalina 或更高)
- Python 3.9+
- Git

### 安装步骤
```bash
# 1. 克隆仓库
git clone https://github.com/chenhuan-stec/nxbt-macos.git
cd nxbt-macos

# 2. 安装依赖
pip install -e .

# 3. 运行测试
python3 test_demo.py
```

## 🧪 代码规范

### Python 代码风格
- 遵循 PEP 8 规范
- 使用类型注解
- 添加适当的文档字符串
- 保持代码简洁清晰

### 提交信息规范
- 使用英文撰写提交信息
- 采用 Conventional Commits 格式
- 简要说明更改内容

### 测试要求
- 新功能需要包含测试用例
- 保持现有测试通过
- 测试覆盖率不应降低

## 🐛 问题分类

### Bug 报告
- **严重性**: 高/中/低
- **影响范围**: 核心功能/辅助功能/文档
- **复现性**: 总是/有时/难以复现

### 功能请求
- **优先级**: 高/中/低
- **复杂度**: 简单/中等/复杂
- **影响范围**: 核心功能/辅助功能/用户体验

## 🔧 开发流程

### 分支管理
- `main`: 稳定版本
- `develop`: 开发分支
- `feature/*`: 功能分支
- `bugfix/*`: Bug修复分支
- `release/*`: 发布分支

### 版本发布
- 遵循语义化版本规范 (SemVer)
- 发布前需通过所有测试
- 更新 CHANGELOG.md

## 📚 文档要求

### 代码文档
- 所有公共 API 必须有文档字符串
- 复杂算法需要注释说明
- 更新 README.md 反映新功能

### 用户文档
- 提供清晰的安装说明
- 包含使用示例
- 常见问题解答

## 🤝 行为准则

请遵守我们的行为准则：
- 尊重所有贡献者
- 建设性的讨论和反馈
- 包容和友好的环境

## 📞 联系方式

- 项目负责人: 代码大师
- 问题讨论: GitHub Issues
- 实时交流: Discord/Telegram (如果设置)

## 🙏 致谢

感谢所有为项目做出贡献的开发者！

---

*本贡献指南根据项目发展需要会进行更新。*