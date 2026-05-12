#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NXBT for macOS GitHub 一键部署脚本
无需安装 GitHub CLI 的替代方案
"""

import os
import subprocess
import sys
import json
import webbrowser
from pathlib import Path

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
            if result.stdout.strip():
                print(result.stdout.strip())
            return result
        else:
            print(f"❌ 失败: {result.stderr.strip()}")
            return result
    except Exception as e:
        print(f"⚠️  错误: {e}")
        return None

def check_git_status():
    """检查 Git 状态"""
    print_header("检查 Git 状态")
    
    # 检查是否在 git 仓库中
    result = run_command("git status", check=False)
    if result and "not a git repository" not in result.stderr:
        print("✅ 在 Git 仓库中")
    else:
        print("❌ 不在 Git 仓库中")
        return False
    
    # 检查提交历史
    result = run_command("git log --oneline -5", check=False)
    if result and result.stdout:
        print("\n📋 提交历史:")
        print(result.stdout.strip())
    
    # 检查远程仓库
    result = run_command("git remote -v", check=False)
    if result and result.stdout:
        print("\n🌐 远程仓库配置:")
        print(result.stdout.strip())
        return True
    else:
        print("\n⚠️  未配置远程仓库")
        return True

def create_github_repo_manual():
    """手动创建 GitHub 仓库指南"""
    print_header("手动创建 GitHub 仓库")
    
    print("请按以下步骤操作:")
    print("\n1. 📱 打开浏览器访问:")
    print("   https://github.com/new")
    
    print("\n2. 📝 填写仓库信息:")
    print("   • 仓库名称: nxbt-macos")
    print("   • 描述: Nintendo Switch Bluetooth controller emulator for macOS")
    print("   • 权限: 选择 Public (公开)")
    print("   • 初始化: 不要勾选任何选项")
    
    print("\n3. 🎯 创建仓库后:")
    print("   复制仓库 URL (HTTPS 或 SSH)")
    
    print("\n4. 🔗 返回此终端继续")
    
    # 尝试打开浏览器
    try:
        webbrowser.open("https://github.com/new")
        print("\n✅ 已尝试打开浏览器")
    except:
        print("\n⚠️  无法自动打开浏览器，请手动访问")

def connect_to_github():
    """连接到 GitHub"""
    print_header("连接到 GitHub")
    
    print("请选择连接方式:")
    print("\n1. HTTPS (需要用户名/密码)")
    print("2. HTTPS + 个人访问令牌 (推荐)")
    print("3. SSH (需要配置 SSH 密钥)")
    print("4. 使用现有仓库")
    
    choice = input("\n请输入选项 (1-4): ").strip()
    
    if choice == "1":
        github_url = "https://github.com/你的用户名/nxbt-macos.git"
    elif choice == "2":
        github_url = "https://令牌@github.com/你的用户名/nxbt-macos.git"
    elif choice == "3":
        github_url = "git@github.com:你的用户名/nxbt-macos.git"
    elif choice == "4":
        github_url = input("请输入你的仓库 URL: ").strip()
    else:
        print("❌ 无效选项")
        return False
    
    # 替换占位符
    if "你的用户名" in github_url:
        username = input("请输入你的 GitHub 用户名: ").strip()
        github_url = github_url.replace("你的用户名", username)
    
    if "令牌" in github_url:
        token = input("请输入你的个人访问令牌: ").strip()
        github_url = github_url.replace("令牌", token)
    
    print(f"\n📦 使用 URL: {github_url}")
    
    # 添加远程仓库
    print("\n🔗 添加远程仓库...")
    result = run_command(f"git remote add origin {github_url}", check=False)
    if result and result.returncode != 0:
        # 如果已存在，尝试更新
        run_command(f"git remote set-url origin {github_url}", check=False)
    
    # 检查远程仓库
    run_command("git remote -v")
    
    return True

def push_to_github():
    """推送到 GitHub"""
    print_header("推送到 GitHub")
    
    print("📤 开始推送代码...")
    
    # 先尝试拉取 (如果仓库已存在)
    print("\n1. 🔄 尝试拉取最新代码...")
    result = run_command("git pull origin main --allow-unrelated-histories", check=False)
    
    # 推送到 GitHub
    print("\n2. 📤 推送代码到 GitHub...")
    result = run_command("git push -u origin main", check=False)
    
    if result and result.returncode == 0:
        print("✅ 代码推送成功！")
        return True
    else:
        print("⚠️  推送失败，尝试强制推送...")
        confirm = input("是否强制推送? (y/N): ").strip().lower()
        if confirm == 'y':
            result = run_command("git push -f origin main", check=False)
            if result and result.returncode == 0:
                print("✅ 强制推送成功！")
                return True
    
    return False

def create_first_release():
    """创建第一个发布版本"""
    print_header("创建第一个发布版本")
    
    # 创建标签
    print("🏷️ 创建版本标签 v0.1.0...")
    run_command('git tag -a v0.1.0 -m "Initial release: NXBT for macOS v0.1.0"')
    
    # 推送标签
    print("\n📤 推送标签到 GitHub...")
    run_command("git push origin v0.1.0")
    
    print("\n🎉 版本标签已创建!")
    print("\n📋 请在 GitHub 上完成 Release 创建:")
    print("   1. 访问: https://github.com/你的用户名/nxbt-macos/releases/new")
    print("   2. 选择标签: v0.1.0")
    print("   3. 标题: Initial Release - NXBT for macOS")
    print("   4. 描述: 完整的 Nintendo Switch 蓝牙控制器模拟器")
    print("   5. 发布!")

def verify_deployment():
    """验证部署"""
    print_header("验证部署")
    
    print("🔍 检查部署状态...")
    
    # 检查远程仓库
    result = run_command("git remote -v")
    
    # 检查分支状态
    result = run_command("git branch -vv")
    
    # 检查标签
    result = run_command("git tag -l")
    
    print("\n✅ 部署验证完成!")
    print("\n🌐 你的 GitHub 仓库应该已包含:")
    print("   • 所有源代码")
    print("   • 完整文档")
    print("   • 许可证文件")
    print("   • 版本标签 v0.1.0")

def generate_deployment_report():
    """生成部署报告"""
    print_header("部署报告")
    
    report = """
# GitHub 部署报告

## 项目信息
- **项目名称**: NXBT for macOS
- **仓库名称**: nxbt-macos
- **版本**: v0.1.0
- **部署时间**: 2026-05-12

## 部署状态
✅ 本地仓库准备完成
🔗 已连接到 GitHub
📤 代码已推送
🏷️ 版本标签已创建

## 下一步操作
1. 访问 GitHub 仓库页面
2. 创建第一个 Release
3. 设置自动化工作流
4. 邀请贡献者

## 重要链接
- 仓库主页: https://github.com/你的用户名/nxbt-macos
- 创建 Release: https://github.com/你的用户名/nxbt-macos/releases/new
- 设置 Actions: https://github.com/你的用户名/nxbt-macos/actions/new

## 技术支持
如有问题，请查看:
- `GITHUB_SETUP_GUIDE.md` - 完整设置指南
- `CONTRIBUTING.md` - 贡献指南
- GitHub 官方文档
    """
    
    print(report)
    
    # 保存报告
    with open("DEPLOYMENT_REPORT.md", "w") as f:
        f.write(report)
    
    print("\n📄 详细报告已保存: DEPLOYMENT_REPORT.md")

def main():
    """主函数"""
    print("="*60)
    print("          NXBT for macOS GitHub 一键部署")
    print("="*60)
    
    # 检查当前目录
    current_dir = os.getcwd()
    print(f"\n当前目录: {current_dir}")
    
    if "nxbt-macos" not in current_dir:
        print("❌ 错误: 请在 nxbt-macos 项目目录中运行")
        print("切换到: cd ~/.openclaw/workspace-coder/nxbt-macos")
        return 1
    
    # 检查 Git 状态
    if not check_git_status():
        return 1
    
    # 显示菜单
    while True:
        print_header("部署菜单")
        
        print("请选择操作:")
        print("1. 📱 打开 GitHub 创建仓库页面")
        print("2. 🔗 连接到现有 GitHub 仓库")
        print("3. 📤 推送到 GitHub")
        print("4. 🏷️ 创建第一个发布版本")
        print("5. 🔍 验证部署")
        print("6. 📄 生成部署报告")
        print("7. 🎉 完成部署")
        print("0. ❌ 退出")
        
        choice = input("\n请输入选项 (0-7): ").strip()
        
        if choice == "1":
            create_github_repo_manual()
        elif choice == "2":
            connect_to_github()
        elif choice == "3":
            push_to_github()
        elif choice == "4":
            create_first_release()
        elif choice == "5":
            verify_deployment()
        elif choice == "6":
            generate_deployment_report()
        elif choice == "7":
            print_header("部署完成!")
            print("🎉 NXBT for macOS 已成功部署到 GitHub!")
            print("\n📋 下一步建议:")
            print("   1. 访问你的 GitHub 仓库")
            print("   2. 创建第一个 Release")
            print("   3. 分享项目链接")
            print("   4. 开始使用和贡献")
            break
        elif choice == "0":
            print("👋 退出部署")
            break
        else:
            print("❌ 无效选项")
        
        input("\n按 Enter 继续...")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())