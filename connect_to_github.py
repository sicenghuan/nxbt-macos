#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NXBT for macOS GitHub 连接助手
此脚本帮助将项目连接到 GitHub 进行备份
"""

import os
import subprocess
import sys

def print_header(text):
    """打印标题"""
    print("\n" + "="*60)
    print(f"🚀 {text}")
    print("="*60)

def run_command(cmd, check=True):
    """运行命令"""
    print(f"\n执行: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ 成功")
            if result.stdout:
                print(result.stdout)
        else:
            print(f"❌ 失败: {result.stderr}")
        return result
    except Exception as e:
        print(f"⚠️  错误: {e}")
        return None

def check_current_status():
    """检查当前状态"""
    print_header("检查当前状态")
    
    # 检查 git 仓库
    result = run_command("git status", check=False)
    if result and "not a git repository" not in result.stderr:
        print("✅ Git 仓库已初始化")
    else:
        print("❌ 未找到 Git 仓库")
        return False
    
    # 检查提交历史
    print_header("提交历史")
    run_command("git log --oneline -5")
    
    # 检查远程仓库
    print_header("远程仓库配置")
    result = run_command("git remote -v", check=False)
    if result and result.stdout:
        print("✅ 远程仓库已配置")
        print(result.stdout)
    else:
        print("❌ 未配置远程仓库")
    
    return True

def show_connection_options():
    """显示连接选项"""
    print_header("GitHub 连接选项")
    
    print("请选择以下选项之一连接到 GitHub:")
    print("\n选项 1: 使用 GitHub CLI (推荐)")
    print("  需要先安装: brew install gh")
    print("  然后运行: gh auth login")
    print("  最后: gh repo create nxbt-macos --public --push")
    
    print("\n选项 2: 手动创建仓库")
    print("  1. 访问: https://github.com/new")
    print("  2. 仓库名称: nxbt-macos")
    print("  3. 描述: Nintendo Switch Bluetooth controller emulator for macOS")
    print("  4. 选择公开 (Public)")
    print("  5. 不要初始化 README (我们已经有了)")
    print("  6. 创建后运行以下命令:")
    print("     git remote add origin https://github.com/你的用户名/nxbt-macos.git")
    print("     git push -u origin main")
    
    print("\n选项 3: 使用现有仓库")
    print("  如果你已经有 GitHub 仓库:")
    print("  git remote add origin 你的仓库URL")
    print("  git push -u origin main")
    
    print("\n选项 4: 使用 SSH 密钥")
    print("  1. 生成 SSH 密钥: ssh-keygen -t ed25519 -C '你的邮箱'")
    print("  2. 添加到 GitHub: https://github.com/settings/keys")
    print("  3. 使用 SSH URL: git@github.com:你的用户名/nxbt-macos.git")

def generate_github_url():
    """生成 GitHub URL 示例"""
    print_header("GitHub URL 示例")
    
    print("根据你的设置，使用以下 URL 格式:")
    print("\n1. HTTPS (需要用户名/密码或令牌):")
    print("   https://github.com/你的用户名/nxbt-macos.git")
    
    print("\n2. HTTPS + 令牌 (更安全):")
    print("   https://令牌@github.com/你的用户名/nxbt-macos.git")
    
    print("\n3. SSH (需要设置 SSH 密钥):")
    print("   git@github.com:你的用户名/nxbt-macos.git")
    
    print("\n4. GitHub CLI (自动处理):")
    print("   无需手动输入 URL")

def show_quick_commands():
    """显示快速命令"""
    print_header("快速命令参考")
    
    print("一旦你有了仓库 URL，运行以下命令:")
    print("\n# 添加远程仓库")
    print("git remote add origin 你的仓库URL")
    
    print("\n# 推送代码")
    print("git push -u origin main")
    
    print("\n# 推送标签")
    print("git push --tags")
    
    print("\n# 创建第一个发布版本")
    print("git tag -a v0.1.0 -m 'Initial release'")
    print("git push origin v0.1.0")

def check_github_cli():
    """检查 GitHub CLI 是否可用"""
    print_header("检查 GitHub CLI")
    
    result = run_command("gh --version", check=False)
    if result and result.returncode == 0:
        print("✅ GitHub CLI 已安装")
        
        # 检查登录状态
        print("\n检查 GitHub CLI 登录状态...")
        run_command("gh auth status", check=False)
        
        return True
    else:
        print("❌ GitHub CLI 未安装")
        print("\n安装方法:")
        print("  macOS: brew install gh")
        print("  Linux: sudo apt install gh 或使用官方安装脚本")
        print("  Windows: winget install GitHub.cli")
        return False

def create_github_repo_with_cli():
    """使用 GitHub CLI 创建仓库"""
    print_header("使用 GitHub CLI 创建仓库")
    
    if not check_github_cli():
        return False
    
    print("\n使用以下命令创建仓库:")
    print("gh repo create nxbt-macos \\")
    print("  --description='Nintendo Switch Bluetooth controller emulator for macOS' \\")
    print("  --public \\")
    print("  --source=. \\")
    print("  --remote=origin \\")
    print("  --push")
    
    print("\n或者使用交互模式:")
    print("gh repo create")
    
    return True

def main():
    """主函数"""
    print("="*60)
    print("          NXBT for macOS GitHub 连接助手")
    print("="*60)
    
    # 检查当前目录
    current_dir = os.getcwd()
    print(f"\n当前目录: {current_dir}")
    
    # 检查是否是项目目录
    if not os.path.exists("src/nxbt_macos"):
        print("❌ 错误: 不在 NXBT for macOS 项目目录中")
        print("请切换到: ~/.openclaw/workspace-coder/nxbt-macos/")
        return 1
    
    # 检查当前状态
    if not check_current_status():
        return 1
    
    # 显示连接选项
    show_connection_options()
    
    # 生成 URL 示例
    generate_github_url()
    
    # 检查 GitHub CLI
    create_github_repo_with_cli()
    
    # 显示快速命令
    show_quick_commands()
    
    # 总结
    print_header("总结与下一步")
    
    print("📋 完成以下步骤备份到 GitHub:")
    print("\n1. 确保你有 GitHub 账号")
    print("2. 选择上述连接选项之一")
    print("3. 获取仓库 URL")
    print("4. 运行连接命令")
    print("5. 验证推送成功")
    print("6. 创建第一个发布版本")
    
    print("\n📚 详细指南请查看:")
    print("  GITHUB_SETUP_GUIDE.md - 完整设置指南")
    print("  setup_github.sh - 自动化脚本")
    
    print("\n🔧 如果需要帮助:")
    print("  1. 查看 GitHub 文档")
    print("  2. 搜索相关教程")
    print("  3. 联系项目维护者")
    
    print("\n" + "="*60)
    print("🎉 准备好连接到 GitHub 了吗？")
    print("="*60)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())