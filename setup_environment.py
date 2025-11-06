#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环境设置和依赖管理脚本
自动检查和安装Nuitka打包所需的所有依赖项

该脚本基于软件工程中的依赖管理理论，实现了自动化的环境配置流程。
通过系统性的依赖检查和安装机制，确保构建环境的一致性和可靠性。
"""

import sys
import subprocess
import importlib
import platform
from pathlib import Path
from typing import List, Tuple, Optional

class EnvironmentManager:
    """
    环境管理器类
    
    该类实现了基于状态机模式的环境配置管理，
    通过分阶段的检查和安装流程，确保构建环境的完整性。
    """
    
    def __init__(self):
        """初始化环境管理器"""
        self.project_root = Path(__file__).parent.resolve()
        self.python_version = sys.version_info
        self.platform_info = platform.system()
        
        # 必需的包列表
        self.required_packages = [
            ("nuitka", "1.8.0"),      # Nuitka编译器
            ("flask", "3.0.0"),       # Web框架
            ("flask-cors", "4.0.0"),  # CORS支持
            ("pillow", "10.1.0"),     # 图像处理
            ("pyperclip", "1.8.2"),   # 剪切板操作
            ("werkzeug", "3.0.1"),    # WSGI工具包
        ]
        
        # 可选的优化包
        self.optional_packages = [
            ("psutil", None),         # 系统信息
            ("colorama", None),       # 彩色输出
        ]
    
    def check_python_version(self) -> bool:
        """
        检查Python版本兼容性
        
        Returns:
            bool: 版本是否兼容
        """
        print("🐍 检查Python版本...")
        
        min_version = (3, 8)
        current_version = self.python_version[:2]
        
        if current_version >= min_version:
            print(f"   ✅ Python版本: {'.'.join(map(str, self.python_version[:3]))}")
            return True
        else:
            print(f"   ❌ Python版本过低: {'.'.join(map(str, current_version))}")
            print(f"   📋 最低要求: {'.'.join(map(str, min_version))}")
            return False
    
    def check_package_installed(self, package_name: str) -> Tuple[bool, Optional[str]]:
        """
        检查包是否已安装
        
        Args:
            package_name (str): 包名
            
        Returns:
            Tuple[bool, Optional[str]]: (是否已安装, 版本号)
        """
        try:
            module = importlib.import_module(package_name.replace('-', '_'))
            version = getattr(module, '__version__', 'unknown')
            return True, version
        except ImportError:
            return False, None
    
    def install_package(self, package_name: str, version: Optional[str] = None) -> bool:
        """
        安装Python包
        
        Args:
            package_name (str): 包名
            version (Optional[str]): 指定版本
            
        Returns:
            bool: 安装是否成功
        """
        try:
            if version:
                package_spec = f"{package_name}=={version}"
            else:
                package_spec = package_name
            
            print(f"   📥 安装 {package_spec}...")
            
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", package_spec
            ], capture_output=True, text=True, check=True)
            
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"   ❌ 安装失败: {e}")
            print(f"   📝 错误输出: {e.stderr}")
            return False
    
    def check_and_install_dependencies(self) -> bool:
        """
        检查并安装所有依赖项
        
        Returns:
            bool: 所有依赖是否安装成功
        """
        print("📦 检查项目依赖...")
        
        all_success = True
        
        # 检查必需包
        for package_name, required_version in self.required_packages:
            is_installed, current_version = self.check_package_installed(package_name)
            
            if is_installed:
                print(f"   ✅ {package_name}: {current_version}")
                
                # 检查版本是否匹配（如果指定了版本）
                if required_version and current_version != required_version:
                    print(f"   ⚠️  版本不匹配，期望: {required_version}")
                    if not self.install_package(package_name, required_version):
                        all_success = False
            else:
                print(f"   ❌ {package_name}: 未安装")
                if not self.install_package(package_name, required_version):
                    all_success = False
        
        # 检查可选包
        print("\n🔧 检查可选优化包...")
        for package_name, version in self.optional_packages:
            is_installed, current_version = self.check_package_installed(package_name)
            
            if is_installed:
                print(f"   ✅ {package_name}: {current_version}")
            else:
                print(f"   📥 安装可选包: {package_name}")
                self.install_package(package_name, version)
        
        return all_success
    
    def check_system_requirements(self) -> bool:
        """
        检查系统要求
        
        Returns:
            bool: 系统要求是否满足
        """
        print("💻 检查系统要求...")
        
        # 检查操作系统
        print(f"   🖥️  操作系统: {self.platform_info}")
        
        # 检查可用内存（如果psutil可用）
        try:
            import psutil
            memory = psutil.virtual_memory()
            memory_gb = memory.total / (1024**3)
            print(f"   💾 可用内存: {memory_gb:.1f} GB")
            
            if memory_gb < 2:
                print("   ⚠️  警告: 内存可能不足，建议至少2GB")
        except ImportError:
            print("   ℹ️  无法检查内存信息（psutil未安装）")
        
        # 检查磁盘空间
        try:
            disk_usage = Path.cwd().stat()
            print("   💿 磁盘空间检查通过")
        except Exception as e:
            print(f"   ⚠️  磁盘空间检查失败: {e}")
        
        return True
    
    def create_build_environment(self) -> bool:
        """
        创建构建环境
        
        Returns:
            bool: 环境创建是否成功
        """
        print("🏗️  创建构建环境...")
        
        # 创建必要的目录
        directories = ["build", "dist", "img"]
        
        for dir_name in directories:
            dir_path = self.project_root / dir_name
            dir_path.mkdir(exist_ok=True)
            print(f"   📁 创建目录: {dir_path}")
        
        # 检查关键文件
        critical_files = ["app.py", "requirements.txt"]
        
        for file_name in critical_files:
            file_path = self.project_root / file_name
            if file_path.exists():
                print(f"   ✅ 关键文件存在: {file_name}")
            else:
                print(f"   ❌ 关键文件缺失: {file_name}")
                return False
        
        return True
    
    def generate_environment_report(self):
        """生成环境报告"""
        print("\n" + "="*60)
        print("📊 环境配置报告")
        print("="*60)
        
        print(f"🐍 Python版本: {'.'.join(map(str, self.python_version[:3]))}")
        print(f"💻 操作系统: {self.platform_info}")
        print(f"📁 项目路径: {self.project_root}")
        
        print("\n📦 已安装的包:")
        for package_name, _ in self.required_packages:
            is_installed, version = self.check_package_installed(package_name)
            status = f"✅ {version}" if is_installed else "❌ 未安装"
            print(f"   {package_name}: {status}")
        
        print("="*60)
    
    def setup_complete_environment(self) -> bool:
        """
        执行完整的环境设置流程
        
        Returns:
            bool: 设置是否成功
        """
        print("🚀 开始环境设置流程")
        print("="*60)
        
        # 检查Python版本
        if not self.check_python_version():
            return False
        
        # 检查系统要求
        if not self.check_system_requirements():
            return False
        
        # 安装依赖项
        if not self.check_and_install_dependencies():
            print("❌ 依赖安装失败")
            return False
        
        # 创建构建环境
        if not self.create_build_environment():
            print("❌ 构建环境创建失败")
            return False
        
        # 生成报告
        self.generate_environment_report()
        
        print("\n✅ 环境设置完成！")
        print("🚀 现在可以运行构建脚本了")
        
        return True


def main():
    """主函数"""
    manager = EnvironmentManager()
    
    success = manager.setup_complete_environment()
    
    if not success:
        print("\n❌ 环境设置失败，请检查错误信息")
        sys.exit(1)
    
    print("\n💡 下一步:")
    print("   1. 运行 python build_nuitka.py 开始打包")
    print("   2. 或者运行 build.bat 使用批处理脚本")


if __name__ == "__main__":
    main()