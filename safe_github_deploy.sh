#!/bin/bash
# 安全的 GitHub 部署脚本 - 不存储密码

set -e

echo "🔐 安全 GitHub 部署脚本"
echo "="*50

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_success() { echo -e "${GREEN}✅ $1${NC}"; }
print_error() { echo -e "${RED}❌ $1${NC}"; }
print_warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }

# 安全警告
print_warning "重要安全提醒:"
echo "- 不要在脚本中硬编码密码"
echo "- 使用环境变量或交互式输入"
echo "- 建议使用个人访问令牌"
echo ""

# GitHub 信息
GITHUB_USER="39731746@qq.com"
REPO_NAME="nxbt-macos"
REPO_DESC="Nintendo Switch Bluetooth controller emulator for macOS"

echo "📋 部署信息:"
echo "  - 用户名: $GITHUB_USER"
echo "  - 仓库名: $REPO_NAME"
echo "  - 描述: $REPO_DESC"
echo ""

# 检查是否在正确目录
if [[ ! -f "setup.py" || ! -d "src/nxbt_macos" ]]; then
    print_error "不在 NXBT 项目目录中"
    echo "请切换到: ~/.openclaw/workspace-coder/nxbt-macos"
    exit 1
fi

print_success "项目目录验证通过"

# 检查 Git 状态
echo -e "\n🔍 检查 Git 状态..."
if ! git status &> /dev/null; then
    print_error "不是 Git 仓库"
    exit 1
fi

print_success "Git 仓库已初始化"

# 显示提交历史
echo -e "\n📋 提交历史:"
git log --oneline -3

# 选择认证方式
echo -e "\n🔐 选择认证方式:"
echo "1. 使用个人访问令牌 (推荐)"
echo "2. 使用 SSH 密钥"
echo "3. 手动输入"
echo ""

read -p "请选择 (1-3): " auth_choice

case $auth_choice in
    1)
        # 使用个人访问令牌
        read -sp "请输入个人访问令牌: " github_token
        echo ""
        
        if [[ -z "$github_token" ]]; then
            print_error "令牌不能为空"
            exit 1
        fi
        
        GITHUB_URL="https://$GITHUB_USER:$github_token@github.com/$GITHUB_USER/$REPO_NAME.git"
        ;;
        
    2)
        # 使用 SSH
        GITHUB_URL="git@github.com:$GITHUB_USER/$REPO_NAME.git"
        ;;
        
    3)
        # 手动输入 URL
        read -p "请输入完整的 GitHub URL: " GITHUB_URL
        ;;
        
    *)
        print_error "无效选择"
        exit 1
        ;;
esac

# 创建 GitHub 仓库 (如果需要)
echo -e "\n📦 检查 GitHub 仓库..."
if curl -s "https://api.github.com/repos/$GITHUB_USER/$REPO_NAME" | grep -q "Not Found"; then
    print_warning "仓库不存在，尝试创建..."
    
    # 需要令牌才能创建仓库
    if [[ "$auth_choice" != "1" ]]; then
        print_error "创建仓库需要个人访问令牌"
        echo "请先在网页创建仓库: https://github.com/new"
        read -p "按 Enter 继续..." dummy
    else
        # 使用 API 创建仓库
        echo "正在创建仓库..."
        curl -X POST -H "Authorization: token $github_token" \
             -H "Accept: application/vnd.github.v3+json" \
             https://api.github.com/user/repos \
             -d "{\"name\":\"$REPO_NAME\",\"description\":\"$REPO_DESC\",\"private\":false}" && \
        print_success "仓库创建成功" || \
        print_warning "仓库可能已存在或创建失败"
    fi
else
    print_success "仓库已存在"
fi

# 连接远程仓库
echo -e "\n🔗 连接远程仓库..."
if git remote | grep -q origin; then
    print_warning "远程仓库已存在，更新 URL..."
    git remote set-url origin "$GITHUB_URL"
else
    git remote add origin "$GITHUB_URL"
fi

print_success "远程仓库配置完成"

# 推送代码
echo -e "\n📤 推送代码到 GitHub..."
if git push -u origin main; then
    print_success "代码推送成功！"
else
    print_warning "推送失败，尝试强制推送..."
    read -p "是否强制推送? (y/N): " force_choice
    if [[ "$force_choice" =~ ^[Yy]$ ]]; then
        git push -f origin main && \
        print_success "强制推送成功" || \
        print_error "强制推送失败"
    fi
fi

# 创建版本标签
echo -e "\n🏷️ 创建发布版本..."
read -p "是否创建版本标签 v0.1.0? (y/N): " tag_choice
if [[ "$tag_choice" =~ ^[Yy]$ ]]; then
    git tag -a v0.1.0 -m "Initial release: NXBT for macOS v0.1.0"
    git push origin v0.1.0
    print_success "版本标签 v0.1.0 已创建"
fi

# 验证部署
echo -e "\n🔍 验证部署..."
echo "远程仓库:"
git remote -v
echo -e "\n分支状态:"
git branch -vv

# 安全建议
echo -e "\n🔐 安全建议:"
echo "1. 建议立即修改 GitHub 密码"
echo "2. 使用个人访问令牌替代密码"
echo "3. 启用双重验证 (2FA)"
echo "4. 定期轮换访问令牌"

# 显示仓库信息
echo -e "\n🌐 你的 GitHub 仓库:"
echo "   https://github.com/$GITHUB_USER/$REPO_NAME"
echo -e "\n🎉 部署完成！"

# 清理敏感信息
unset github_token
unset GITHUB_URL