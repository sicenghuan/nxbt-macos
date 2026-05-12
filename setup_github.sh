#!/bin/bash
# NXBT for macOS GitHub 备份设置脚本

set -e

echo "🚀 NXBT for macOS GitHub 备份设置"
echo "="*60

# 检查当前状态
echo "🔍 检查当前状态..."
if [ -d .git ]; then
    echo "✅ Git 仓库已初始化"
    
    # 检查远程仓库
    if git remote -v | grep -q origin; then
        echo "✅ GitHub 远程仓库已配置"
        git remote -v
    else
        echo "⚠️  未配置远程仓库"
    fi
else
    echo "❌ 未找到 Git 仓库，请先运行: git init"
    exit 1
fi

# 检查提交状态
echo ""
echo "📊 检查提交状态..."
git status
echo ""
git log --oneline -5

# 显示 GitHub 配置选项
echo ""
echo "="*60
echo "📋 GitHub 配置选项:"
echo ""
echo "选项1: 连接到现有 GitHub 仓库"
echo "  git remote add origin https://github.com/你的用户名/nxbt-macos.git"
echo "  git push -u origin main"
echo ""
echo "选项2: 创建新 GitHub 仓库"
echo "  1. 访问: https://github.com/new"
echo "  2. 仓库名称: nxbt-macos"
echo "  3. 描述: Nintendo Switch Bluetooth controller emulator for macOS"
echo "  4. 选择公开或私有"
echo "  5. 不初始化 README (我们已经有了)"
echo "  6. 创建后复制仓库 URL"
echo "  7. 运行选项1的命令"
echo ""
echo "选项3: 使用 GitHub CLI (如果已安装)"
echo "  gh repo create nxbt-macos --description=\"NXBT for macOS\" --public --source=. --remote=origin --push"
echo ""
echo "选项4: 使用个人访问令牌 (安全方式)"
echo "  git remote add origin https://令牌@github.com/你的用户名/nxbt-macos.git"
echo "  git push -u origin main"
echo ""
echo "="*60

# 检查 GitHub CLI 是否可用
if command -v gh &> /dev/null; then
    echo "✅ GitHub CLI 已安装"
    echo "使用: gh auth status 检查登录状态"
    echo "使用: gh repo create nxbt-macos --public --push"
else
    echo "⚠️  GitHub CLI 未安装"
    echo "安装: brew install gh"
    echo "或使用网页界面创建仓库"
fi

# 提供备份建议
echo ""
echo "💡 备份建议:"
echo "  1. 将代码推送到 GitHub (主备份)"
echo "  2. 创建发布版本 (v0.1.0)"
echo "  3. 设置 GitHub Actions 自动构建"
echo "  4. 添加 LICENSE 文件"
echo "  5. 设置 issue 模板和贡献指南"
echo ""
echo "🔐 安全注意事项:"
echo "  • 不要提交敏感信息 (API密钥、密码等)"
echo "  • 检查 .gitignore 是否正确配置"
echo "  • 考虑使用私有仓库 (如果需要)"
echo ""
echo "📁 要推送到 GitHub 的文件:"
echo "  • 所有核心源代码 (src/)"
echo "  • 文档和示例 (README.md, examples/)"
echo "  • 配置和安装脚本 (setup.py, install.sh)"
echo "  • 测试文件"
echo "  • 项目文档"

exit 0