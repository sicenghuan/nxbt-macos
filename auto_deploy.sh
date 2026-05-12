#!/bin/bash
# NXBT for macOS 自动部署到 GitHub 脚本

set -e

echo "🚀 NXBT for macOS GitHub 自动部署"
echo "="*60

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}🔍 $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_header() {
    echo -e "\n${BLUE}$1${NC}"
    echo "="*60
}

# 检查是否在项目目录中
check_project_dir() {
    print_header "检查项目目录"
    
    if [[ -f "setup.py" && -d "src/nxbt_macos" ]]; then
        print_success "在 NXBT for macOS 项目目录中"
        return 0
    else
        print_error "不在 NXBT for macOS 项目目录中"
        echo "请切换到: ~/.openclaw/workspace-coder/nxbt-macos/"
        return 1
    fi
}

# 检查 Git 状态
check_git_status() {
    print_header "检查 Git 状态"
    
    if ! git status &> /dev/null; then
        print_error "不是 Git 仓库"
        return 1
    fi
    
    print_success "Git 仓库已初始化"
    
    # 显示提交历史
    echo -e "\n📋 提交历史:"
    git log --oneline -5
    
    # 检查远程仓库
    if git remote -v | grep -q origin; then
        echo -e "\n🌐 远程仓库已配置:"
        git remote -v
        REMOTE_EXISTS=true
    else
        print_warning "未配置远程仓库"
        REMOTE_EXISTS=false
    fi
    
    return 0
}

# 显示部署选项
show_deployment_options() {
    print_header "部署选项"
    
    echo "请选择部署方式:"
    echo ""
    echo "1. 使用 GitHub CLI (需要安装 gh)"
    echo "2. 使用 curl 和 GitHub API (需要访问令牌)"
    echo "3. 手动创建仓库后连接"
    echo "4. 显示详细指南"
    echo "5. 退出"
    echo ""
}

# 选项1: 使用 GitHub CLI
option_github_cli() {
    print_header "使用 GitHub CLI 部署"
    
    # 检查 GitHub CLI 是否安装
    if command -v gh &> /dev/null; then
        print_success "GitHub CLI 已安装"
        
        # 检查登录状态
        if gh auth status &> /dev/null; then
            print_success "GitHub CLI 已登录"
        else
            print_warning "GitHub CLI 未登录"
            echo "请运行: gh auth login"
            return 1
        fi
        
        # 创建仓库
        echo -e "\n📦 创建 GitHub 仓库..."
        gh repo create nxbt-macos \
            --description="Nintendo Switch Bluetooth controller emulator for macOS" \
            --public \
            --source=. \
            --remote=origin \
            --push || {
                print_error "创建仓库失败"
                return 1
            }
        
        print_success "GitHub 仓库创建并推送成功!"
        return 0
    else
        print_error "GitHub CLI 未安装"
        echo "安装方法:"
        echo "  macOS: brew install gh"
        echo "  Linux: 使用官方安装脚本"
        echo "  Windows: winget install GitHub.cli"
        return 1
    fi
}

# 选项2: 使用 GitHub API
option_github_api() {
    print_header "使用 GitHub API 部署"
    
    echo "此方法需要 GitHub 个人访问令牌 (PAT)"
    echo ""
    echo "请先创建访问令牌:"
    echo "1. 访问 https://github.com/settings/tokens"
    echo "2. 点击 'Generate new token'"
    echo "3. 选择 'repo' 权限"
    echo "4. 复制生成的令牌"
    echo ""
    
    read -p "是否已有访问令牌? (y/N): " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "请输入访问令牌: " GITHUB_TOKEN
        read -p "请输入 GitHub 用户名: " GITHUB_USER
        
        if [[ -z "$GITHUB_TOKEN" || -z "$GITHUB_USER" ]]; then
            print_error "令牌和用户名不能为空"
            return 1
        fi
        
        # 使用 GitHub API 创建仓库
        echo -e "\n📦 通过 API 创建仓库..."
        
        REPO_DATA=$(cat <<EOF
{
  "name": "nxbt-macos",
  "description": "Nintendo Switch Bluetooth controller emulator for macOS",
  "homepage": "https://github.com/$GITHUB_USER/nxbt-macos",
  "private": false,
  "has_issues": true,
  "has_projects": true,
  "has_wiki": true
}
EOF
        )
        
        # 创建仓库
        RESPONSE=$(curl -s -X POST \
            -H "Authorization: token $GITHUB_TOKEN" \
            -H "Accept: application/vnd.github.v3+json" \
            https://api.github.com/user/repos \
            -d "$REPO_DATA") || {
                print_error "API 调用失败"
                return 1
            }
        
        # 检查响应
        if echo "$RESPONSE" | grep -q "Bad credentials"; then
            print_error "访问令牌无效"
            return 1
        fi
        
        if echo "$RESPONSE" | grep -q "already exists"; then
            print_warning "仓库已存在"
        else
            print_success "GitHub 仓库创建成功"
        fi
        
        # 添加远程仓库
        echo -e "\n🔗 添加远程仓库..."
        git remote add origin "https://$GITHUB_TOKEN@github.com/$GITHUB_USER/nxbt-macos.git" || {
            git remote set-url origin "https://$GITHUB_TOKEN@github.com/$GITHUB_USER/nxbt-macos.git"
        }
        
        # 推送代码
        echo -e "\n📤 推送代码..."
        git push -u origin main || {
            print_warning "推送失败，尝试强制推送..."
            git push -f origin main
        }
        
        print_success "代码推送成功!"
        return 0
    else
        print_info "请先创建访问令牌"
        return 1
    fi
}

# 选项3: 手动连接
option_manual_connect() {
    print_header "手动连接 GitHub"
    
    echo "请按以下步骤操作:"
    echo ""
    echo "1. 访问 https://github.com/new"
    echo "2. 创建仓库: nxbt-macos"
    echo "3. 复制仓库 URL"
    echo "4. 返回此终端继续"
    echo ""
    
    # 尝试打开浏览器
    if command -v open &> /dev/null; then
        open "https://github.com/new"
        print_success "已打开浏览器"
    fi
    
    echo -e "\n请输入你的 GitHub 仓库 URL:"
    echo "格式: https://github.com/用户名/nxbt-macos.git"
    echo "或: git@github.com:用户名/nxbt-macos.git"
    echo ""
    
    read -p "GitHub URL: " GITHUB_URL
    
    if [[ -z "$GITHUB_URL" ]]; then
        print_error "URL 不能为空"
        return 1
    fi
    
    # 添加远程仓库
    echo -e "\n🔗 连接远程仓库..."
    git remote add origin "$GITHUB_URL" 2>/dev/null || {
        git remote set-url origin "$GITHUB_URL"
        print_info "远程仓库已更新"
    }
    
    # 推送代码
    echo -e "\n📤 推送代码..."
    git push -u origin main 2>/dev/null || {
        print_warning "推送失败，尝试强制推送..."
        git push -f origin main
    }
    
    print_success "手动连接成功!"
    return 0
}

# 创建发布版本
create_release() {
    print_header "创建发布版本"
    
    echo "🏷️ 创建版本标签 v0.1.0..."
    git tag -a v0.1.0 -m "Initial release: NXBT for macOS v0.1.0"
    
    echo -e "\n📤 推送标签..."
    git push origin v0.1.0
    
    print_success "版本 v0.1.0 已创建!"
    
    echo -e "\n📋 请在 GitHub 上完成 Release:"
    echo "访问: https://github.com/你的用户名/nxbt-macos/releases/new"
    echo "选择标签: v0.1.0"
    echo "发布!"
}

# 验证部署
verify_deployment() {
    print_header "验证部署"
    
    echo "🔍 检查部署状态..."
    
    if git remote -v | grep -q origin; then
        print_success "远程仓库已配置"
        git remote -v
    else
        print_error "未配置远程仓库"
    fi
    
    echo -e "\n🌿 分支状态:"
    git branch -vv
    
    echo -e "\n🏷️ 标签列表:"
    git tag -l
    
    print_success "验证完成"
}

# 生成部署报告
generate_report() {
    print_header "生成部署报告"
    
    REPORT="DEPLOYMENT_REPORT_$(date +%Y%m%d_%H%M%S).md"
    
    cat > "$REPORT" <<EOF
# NXBT for macOS GitHub 部署报告

## 部署信息
- **部署时间**: $(date)
- **项目版本**: v0.1.0
- **部署方式**: $DEPLOYMENT_METHOD

## Git 状态
\`\`\`
$(git status)
\`\`\`

## 提交历史
\`\`\`
$(git log --oneline -10)
\`\`\`

## 远程仓库
\`\`\`
$(git remote -v)
\`\`\`

## 分支信息
\`\`\`
$(git branch -vv)
\`\`\`

## 标签
\`\`\`
$(git tag -l)
\`\`\`

## 下一步操作
1. 访问 GitHub 仓库页面
2. 创建第一个 Release
3. 设置自动化工作流
4. 分享项目链接

## 重要链接
- GitHub 仓库: (请填写你的仓库URL)
- 创建 Release: (请填写你的仓库URL)/releases/new

## 技术支持
如有问题，请查看项目文档:
- \`GITHUB_SETUP_GUIDE.md\`
- \`CONTRIBUTING.md\`
- \`README.md\`

EOF
    
    print_success "部署报告已生成: $REPORT"
}

# 主函数
main() {
    # 检查项目目录
    check_project_dir || exit 1
    
    # 检查 Git 状态
    check_git_status || exit 1
    
    # 显示选项
    show_deployment_options
    
    read -p "请选择选项 (1-5): " choice
    
    case $choice in
        1)
            DEPLOYMENT_METHOD="GitHub CLI"
            option_github_cli
            ;;
        2)
            DEPLOYMENT_METHOD="GitHub API"
            option_github_api
            ;;
        3)
            DEPLOYMENT_METHOD="手动连接"
            option_manual_connect
            ;;
        4)
            print_header "详细部署指南"
            echo "请查看以下文档:"
            echo "1. GITHUB_SETUP_GUIDE.md - 完整设置指南"
            echo "2. deploy_to_github.py - 交互式部署脚本"
            echo "3. setup_github.sh - 自动化脚本"
            echo ""
            echo "或访问 GitHub 官方文档:"
            echo "https://docs.github.com"
            return 0
            ;;
        5)
            print_info "退出部署"
            exit 0
            ;;
        *)
            print_error "无效选项"
            exit 1
            ;;
    esac
    
    if [[ $? -eq 0 ]]; then
        # 验证部署
        verify_deployment
        
        # 创建发布版本
        read -p "是否创建发布版本 v0.1.0? (y/N): " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            create_release
        fi
        
        # 生成报告
        generate_report
        
        print_header "部署完成!"
        echo -e "${GREEN}🎉 NXBT for macOS 已成功部署到 GitHub!${NC}"
        echo ""
        echo "📋 下一步建议:"
        echo "1. 访问你的 GitHub 仓库"
        echo "2. 创建第一个 Release"
        echo "3. 设置自动化工作流"
        echo "4. 分享项目链接"
        echo "5. 开始使用和贡献"
    else
        print_error "部署失败"
        echo "请查看错误信息并重试"
    fi
}

# 运行主函数
main