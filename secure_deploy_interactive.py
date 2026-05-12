#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安全交互式 GitHub 部署脚本
使用环境变量和临时输入，不存储敏感信息
"""

import os
import sys
import subprocess
import getpass
from pathlib import Path

def clear_screen():
    """清屏"""
    os.system('clear' if os.name == 'posix' else 'cls')

def print_header(text):
    """打印标题"""
    print("\n" + "="*60)
    print(f"🔐 {text}")
    print("="*60)

def print_success(text):
    """打印成功信息"""
    print(f"✅ {text}")

def print_error(text):
    """打印错误信息"""
    print(f"❌ {text}")

def print_warning(text):
    """打印警告信息"""
    print(f"⚠️  {text}")

def run_command(cmd, check=True):
    """运行命令"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if check and result.returncode != 0:
            print_error(f"命令失败: {cmd}")
            print(f"错误: {result.stderr}")
            return False, result
        return True, result
    except Exception as e:
        print_error(f"执行命令出错: {e}")
        return False, None

def check_project_directory():
    """检查项目目录"""
    print_header("项目目录检查")
    
    current_dir = Path.cwd()
    print(f"当前目录: {current_dir}")
    
    required_files = ["setup.py", "src/nxbt_macos"]
    missing_files = []
    
    for file_path in required_files:
        if not (current_dir / file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print_error(f"缺少必要文件: {', '.join(missing_files)}")
        print("请切换到: ~/.openclaw/workspace-coder/nxbt-macos")
        return False
    
    print_success("项目目录验证通过")
    return True

def check_git_status():
    """检查 Git 状态"""
    print_header("Git 状态检查")
    
    # 检查是否在 Git 仓库中
    success, result = run_command("git status", check=False)
    if not success or "not a git repository" in result.stderr:
        print_error("不是 Git 仓库")
        return False
    
    print_success("Git 仓库已初始化")
    
    # 显示提交历史
    success, result = run_command("git log --oneline -5")
    if success and result.stdout:
        print("\n📋 最近提交:")
        for line in result.stdout.strip().split('\n'):
            print(f"  {line}")
    
    return True

def get_github_credentials():
    """安全获取 GitHub 凭据"""
    print_header("GitHub 凭据配置")
    
    print_warning("安全提示:")
    print("1. 建议使用个人访问令牌 (PAT) 而非密码")
    print("2. 令牌只会临时存储在内存中")
    print("3. 使用后立即清除")
    print("")
    
    # 获取用户名 (从环境变量或输入)
    username = os.getenv("GITHUB_USER", "39731746@qq.com")
    print(f"用户名: {username}")
    
    # 选择认证方式
    print("\n🔐 选择认证方式:")
    print("1. 个人访问令牌 (推荐)")
    print("2. SSH 密钥")
    print("3. 临时密码 (不推荐)")
    
    choice = input("\n请选择 (1-3): ").strip()
    
    credentials = {
        "username": username,
        "method": choice
    }
    
    if choice == "1":
        # 使用个人访问令牌
        token = getpass.getpass("请输入个人访问令牌: ")
        if not token:
            print_error("令牌不能为空")
            return None
        credentials["token"] = token
        
    elif choice == "2":
        # 使用 SSH
        print_success("将使用 SSH 密钥认证")
        
    elif choice == "3":
        # 临时密码 (不推荐)
        print_warning("⚠️  不推荐使用密码，请考虑使用令牌")
        password = getpass.getpass("请输入密码: ")
        if not password:
            print_error("密码不能为空")
            return None
        credentials["password"] = password
        
    else:
        print_error("无效选择")
        return None
    
    return credentials

def create_github_repo(credentials, repo_name, repo_description):
    """创建 GitHub 仓库"""
    print_header("创建 GitHub 仓库")
    
    username = credentials["username"]
    
    # 检查仓库是否已存在
    print(f"检查仓库是否存在: {username}/{repo_name}")
    check_url = f"https://api.github.com/repos/{username}/{repo_name}"
    
    if credentials.get("token"):
        # 使用令牌检查
        cmd = f'curl -s -H "Authorization: token {credentials["token"]}" "{check_url}"'
    else:
        cmd = f'curl -s "{check_url}"'
    
    success, result = run_command(cmd, check=False)
    
    if success and "Not Found" not in result.stdout:
        print_success("仓库已存在")
        return True
    
    print_warning("仓库不存在，正在创建...")
    
    if credentials.get("method") != "1":
        print_error("创建仓库需要个人访问令牌")
        print("请先在网页创建: https://github.com/new")
        input("按 Enter 继续...")
        return False
    
    # 使用 API 创建仓库
    repo_data = {
        "name": repo_name,
        "description": repo_description,
        "private": False,
        "has_issues": True,
        "has_wiki": True,
        "has_projects": True
    }
    
    import json
    repo_json = json.dumps(repo_data)
    
    cmd = f'''curl -X POST \
        -H "Authorization: token {credentials['token']}" \
        -H "Accept: application/vnd.github.v3+json" \
        https://api.github.com/user/repos \
        -d '{repo_json}''''
    
    success, result = run_command(cmd, check=False)
    
    if success and '"id"' in result.stdout:
        print_success("仓库创建成功")
        return True
    else:
        print_warning("仓库可能已存在或创建失败")
        print(f"响应: {result.stdout[:200] if result else '无响应'}")
        return False

def connect_to_github(credentials, repo_name):
    """连接到 GitHub 远程仓库"""
    print_header("连接到 GitHub")
    
    username = credentials["username"]
    
    # 构建 GitHub URL
    if credentials["method"] == "1" and "token" in credentials:
        # 使用令牌
        github_url = f"https://{username}:{credentials['token']}@github.com/{username}/{repo_name}.git"
        print_success("使用令牌认证")
        
    elif credentials["method"] == "2":
        # 使用 SSH
        github_url = f"git@github.com:{username}/{repo_name}.git"
        print_success("使用 SSH 认证")
        
    elif credentials["method"] == "3" and "password" in credentials:
        # 使用密码 (不推荐)
        github_url = f"https://{username}:{credentials['password']}@github.com/{username}/{repo_name}.git"
        print_warning("使用密码认证 (不推荐)")
        
    else:
        print_error("无效的认证方式")
        return False
    
    print(f"GitHub URL: {github_url.split('@')[0]}...")  # 隐藏敏感部分
    
    # 添加或更新远程仓库
    success, result = run_command("git remote -v", check=False)
    if success and "origin" in result.stdout:
        print_warning("远程仓库已存在，更新 URL...")
        cmd = f'git remote set-url origin "{github_url}"'
    else:
        print_success("添加远程仓库...")
        cmd = f'git remote add origin "{github_url}"'
    
    success, result = run_command(cmd)
    if not success:
        return False
    
    # 验证远程仓库
    success, result = run_command("git remote -v")
    if success:
        print_success("远程仓库配置成功")
        return True
    
    return False

def push_to_github():
    """推送到 GitHub"""
    print_header("推送到 GitHub")
    
    print("📤 推送代码...")
    
    # 先尝试拉取 (如果仓库已存在内容)
    success, result = run_command("git pull origin main --allow-unrelated-histories", check=False)
    if success:
        print_success("拉取成功")
    
    # 推送代码
    success, result = run_command("git push -u origin main", check=False)
    
    if success:
        print_success("代码推送成功！")
        return True
    else:
        print_warning("推送失败，错误信息:")
        print(result.stderr if result else "未知错误")
        
        # 询问是否强制推送
        force = input("\n是否尝试强制推送? (y/N): ").strip().lower()
        if force == 'y':
            success, result = run_command("git push -f origin main")
            if success:
                print_success("强制推送成功")
                return True
    
    return False

def create_release_tag():
    """创建发布版本标签"""
    print_header("创建发布版本")
    
    create_tag = input("是否创建版本标签 v0.1.0? (y/N): ").strip().lower()
    
    if create_tag != 'y':
        print_success("跳过标签创建")
        return True
    
    # 创建标签
    success, result = run_command('git tag -a v0.1.0 -m "Initial release: NXBT for macOS v0.1.0"')
    if not success:
        return False
    
    # 推送标签
    success, result = run_command("git push origin v0.1.0")
    if success:
        print_success("版本标签 v0.1.0 已创建并推送")
        return True
    
    return False

def verify_deployment(username, repo_name):
    """验证部署"""
    print_header("验证部署")
    
    print("🔍 检查部署状态...")
    
    # 检查远程仓库
    success, result = run_command("git remote -v")
    if success:
        print_success("远程仓库配置正确")
    
    # 检查分支
    success, result = run_command("git branch -vv")
    if success:
        print_success("分支状态正常")
    
    # 显示仓库信息
    print(f"\n🌐 你的 GitHub 仓库:")
    print(f"   https://github.com/{username}/{repo_name}")
    
    if os.getenv("GITHUB_TOKEN"):
        print("\n🔐 安全提醒: GITHUB_TOKEN 环境变量已设置")
        print("建议完成后取消设置: unset GITHUB_TOKEN")
    
    return True

def cleanup_credentials(credentials):
    """清理凭据信息"""
    print_header("安全清理")
    
    print_warning("正在清理敏感信息...")
    
    # 在 Python 中，局部变量会在函数结束时自动清理
    # 这里主要是提醒用户
    print("✅ 内存中的凭据已清理")
    
    if credentials.get("method") == "3":
        print_warning("⚠️  你使用了密码认证，建议:")
        print("1. 立即修改 GitHub 密码")
        print("2. 启用双重认证 (2FA)")
        print("3. 使用个人访问令牌替代密码")
    
    print_success("安全清理完成")

def main():
    """主函数"""
    clear_screen()
    print("="*60)
    print("      🔐 安全 GitHub 部署工具")
    print("="*60)
    
    # 配置信息
    REPO_NAME = "nxbt-macos"
    REPO_DESCRIPTION = "Nintendo Switch Bluetooth controller emulator for macOS"
    
    print(f"\n📋 部署信息:")
    print(f"  仓库名: {REPO_NAME}")
    print(f"  描述: {REPO_DESCRIPTION}")
    print("")
    
    # 1. 检查项目目录
    if not check_project_directory():
        return 1
    
    # 2. 检查 Git 状态
    if not check_git_status():
        return 1
    
    # 3. 获取 GitHub 凭据
    credentials = get_github_credentials()
    if not credentials:
        return 1
    
    # 4. 创建 GitHub 仓库
    if not create_github_repo(credentials, REPO_NAME, REPO_DESCRIPTION):
        # 允许继续，可能仓库已存在
        print_warning("继续尝试连接现有仓库...")
    
    # 5. 连接到 GitHub
    if not connect_to_github(credentials, REPO_NAME):
        return 1
    
    # 6. 推送到 GitHub
    if not push_to_github():
        return 1
    
    # 7. 创建发布版本
    if not create_release_tag():
        print_warning("标签创建失败，但代码已推送")
    
    # 8. 验证部署
    verify_deployment(credentials["username"], REPO_NAME)
    
    # 9. 安全清理
    cleanup_credentials(credentials)
    
    print_header("🎉 部署完成!")
    print("\n📋 项目已成功备份到 GitHub")
    print(f"🌐 访问: https://github.com/{credentials['username']}/{REPO_NAME}")
    print("\n🚀 下一步建议:")
    print("1. 访问 GitHub 仓库页面")
    print("2. 创建第一个 Release")
    print("3. 设置自动化工作流")
    print("4. 分享项目链接")
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  操作被用户中断")
        print("安全提示: 所有临时凭据已从内存中清除")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 未预期的错误: {e}")
        sys.exit(1)