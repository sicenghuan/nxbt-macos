#!/bin/bash
# 最简单的 GitHub 连接脚本

echo "🔗 NXBT for macOS GitHub 连接"
echo "="*50

echo ""
echo "📋 当前状态:"
echo "• 本地 Git 仓库: ✅ 已初始化 (5次提交)"
echo "• 项目文件: ✅ 全部已提交"
echo "• GitHub 连接: 🔄 等待配置"
echo ""

echo "🚀 最简单的连接方法:"
echo ""
echo "1. 打开浏览器访问:"
echo "   https://github.com/new"
echo ""
echo "2. 创建新仓库:"
echo "   名称: nxbt-macos"
echo "   描述: Nintendo Switch Bluetooth controller emulator for macOS"
echo "   权限: Public (公开)"
echo "   不要初始化 README"
echo ""
echo "3. 创建后复制仓库 URL"
echo ""
echo "4. 返回终端运行以下命令:"
echo "   git remote add origin 你的仓库URL"
echo "   git push -u origin main"
echo ""
echo "5. 创建发布版本:"
echo "   git tag -a v0.1.0 -m 'Initial release'"
echo "   git push origin v0.1.0"
echo ""

echo "💡 提示:"
echo "• HTTPS URL 格式: https://github.com/用户名/nxbt-macos.git"
echo "• SSH URL 格式: git@github.com:用户名/nxbt-macos.git"
echo "• 如果遇到权限问题，使用个人访问令牌"
echo ""

echo "📞 需要帮助?"
echo "• 查看 GITHUB_SETUP_GUIDE.md"
echo "• 运行: python3 connect_to_github.py"
echo "• 运行: bash auto_deploy.sh"
echo ""

echo "🎯 立即操作:"
echo "1. 按 Command+空格 打开 Spotlight"
echo "2. 输入 'terminal' 打开新终端"
echo "3. 运行: cd ~/.openclaw/workspace-coder/nxbt-macos"
echo "4. 按照上述步骤操作"
echo ""

echo "="*50
echo "📤 准备好备份了吗？开始吧！"