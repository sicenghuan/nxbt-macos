#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
macOS Switch 控制器 - 安装配置
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="nxbt-macos",
    version="0.1.0",
    author="Huan Chen",
    author_email="your.email@example.com",
    description="macOS 专用的 Nintendo Switch 蓝牙控制器",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/nxbt-macos",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Hardware :: Hardware Drivers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: MacOS :: MacOS X",
    ],
    python_requires=">=3.9",
    install_requires=[
        "pyobjc>=9.0",
        "pyobjc-framework-CoreBluetooth>=9.0",
        "pyobjc-framework-IOBluetooth>=9.0",
        "asyncio; python_version<'3.11'",
        "aiofiles>=23.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-asyncio>=0.20",
            "black>=22.0",
            "flake8>=5.0",
            "mypy>=0.990",
        ],
        "ui": [
            "PyQt6>=6.4.0",
            "PyQt6-WebEngine>=6.4.0",
            "qasync>=0.24.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "nxbt-macos=nxbt_macos.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)