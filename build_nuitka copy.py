#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nuitka打包脚本 - 共享剪切板应用程序
使用Nuitka将Flask应用程序打包为独立的可执行文件

作者: 研究生科研辅导教授
功能: 自动化处理依赖项、静态资源文件以及运行时配置的完整打包解决方案
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

class NuitkaBuilder:
    """
    Nuitka构建器类
    
    该类封装了使用Nuitka进行Python应用程序打包的完整流程，
    包括依赖项分析、资源文件处理、编译参数配置等核心功能。
    """
    
    def __init__(self, project_root: str):
        """
        初始化构建器
        
        Args:
            project_root (str): 项目根目录的绝对路径
        """
        self.project_root = Path(project_root).resolve()
        self.app_name = "SharedClipboard"
        self.main_script = self.project_root / "app.py"
        self.build_dir = self.project_root / "build"
        self.dist_dir = self.project_root / "dist"
        
        # 确保主脚本存在
        if not self.main_script.exists():
            raise FileNotFoundError(f"主脚本文件不存在: {self.main_script}")
    
    def clean_build_dirs(self):
        """清理构建目录"""
        print("🧹 清理构建目录...")
        
        # 清理主要构建输出目录
        for dir_path in [self.build_dir, self.dist_dir]:
            if dir_path.exists():
                try:
                    shutil.rmtree(dir_path)
                    print(f"   ✅ 已删除: {dir_path}")
                except Exception as e:
                    print(f"   ⚠️  删除失败 {dir_path}: {e}")
        
        # 清理缓存文件和中间文件
        cache_dirs = [
            self.project_root / "__pycache__",
            self.project_root / ".nuitka",
            self.project_root / ".build"
        ]
        
        for cache_dir in cache_dirs:
            if cache_dir.exists():
                try:
                    shutil.rmtree(cache_dir)
                    print(f"   ✅ 已清理缓存: {cache_dir}")
                except Exception as e:
                    print(f"   ⚠️  清理失败 {cache_dir}: {e}")
        
        # 清理Nuitka崩溃报告（如果存在）
        crash_report = self.project_root / "nuitka-crash-report.xml"
        if crash_report.exists():
            try:
                crash_report.unlink()
                print(f"   ✅ 已删除崩溃报告")
            except Exception as e:
                print(f"   ⚠️  删除崩溃报告失败: {e}")
    
    def install_dependencies(self):
        """安装构建依赖项"""
        print("📦 检查并安装构建依赖项...")
        
        # 检查Nuitka是否已安装
        try:
            result = subprocess.run([sys.executable, "-m", "nuitka", "--version"], 
                                  capture_output=True, text=True, check=True)
            print(f"   ✅ Nuitka版本: {result.stdout.strip()}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("   📥 安装Nuitka...")
            subprocess.run([sys.executable, "-m", "pip", "install", "nuitka"], check=True)
        
        # 安装项目依赖
        requirements_file = self.project_root / "requirements.txt"
        if requirements_file.exists():
            print("   📥 安装项目依赖...")
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], check=True)
    
    def prepare_resources(self):
        """准备资源文件"""
        print("📁 准备资源文件...")
        
        # 创建资源目录映射
        resource_mappings = {
            "templates": "templates",
            "index.html": "index.html",
            "favicon.ico": "favicon.ico"
        }
        
        # 检查资源文件是否存在
        missing_resources = []
        for src, _ in resource_mappings.items():
            src_path = self.project_root / src
            if not src_path.exists():
                missing_resources.append(src)
        
        if missing_resources:
            print(f"   ⚠️  警告: 以下资源文件不存在: {missing_resources}")
        else:
            print("   ✅ 所有资源文件检查完成")
    
    def build_executable(self):
        """构建可执行文件"""
        print("🔨 开始构建可执行文件...")
        
        # 构建Nuitka命令参数
        nuitka_args = [
            sys.executable, "-m", "nuitka",
            
            # 基本配置
            "--standalone",  # 独立模式，包含所有依赖
            
            # 输出配置
            f"--output-filename={self.app_name}.exe",
            f"--output-dir={self.dist_dir}",
            
            # 优化选项
            "--enable-plugin=anti-bloat",  # 减少文件大小
            "--assume-yes-for-downloads",   # 自动下载依赖
            
            # Flask相关插件
            "--include-package=flask",
            "--include-package=flask_cors",
            "--include-package=werkzeug",
            "--include-package=jinja2",
            "--include-package=markupsafe",
            "--include-package=itsdangerous",
            "--include-package=click",
            
            # 其他依赖包
            "--include-package=PIL",
            "--include-package=pyperclip",
            
            # 包含数据文件
            "--include-data-dir=templates=templates",
            "--include-data-file=index.html=index.html",
            
            # 包含favicon（如果存在）
            "--include-data-file=favicon.ico=favicon.ico" if (self.project_root / "favicon.ico").exists() else "",
            
            # Windows特定配置
            "--windows-console-mode=attach",  # 保持控制台输出
            "--windows-icon-from-ico=favicon.ico" if (self.project_root / "favicon.ico").exists() else "",
            
            # 性能优化（移除--lto=yes避免与中文路径冲突）
            "--remove-output",  # 在开始编译前清理输出目录
            
            # 主脚本
            str(self.main_script)
        ]
        
        # 过滤空参数
        nuitka_args = [arg for arg in nuitka_args if arg]
        
        print("🚀 执行Nuitka编译...")
        print(f"   命令: {' '.join(nuitka_args[:5])} ... (共{len(nuitka_args)}个参数)")
        
        try:
            # 配置环境变量以确保编码一致性
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            
            # 执行构建
            result = subprocess.run(nuitka_args, cwd=self.project_root, check=True, 
                                  capture_output=False, text=True, env=env)
            
            print("✅ 构建成功完成!")
            
            # 检查输出文件
            exe_path = self.dist_dir / f"{self.app_name}.exe"
            if exe_path.exists():
                file_size = exe_path.stat().st_size / (1024 * 1024)  # MB
                print(f"   📦 可执行文件: {exe_path}")
                print(f"   📏 文件大小: {file_size:.2f} MB")
            else:
                print("   ⚠️  警告: 未找到预期的可执行文件")
                
        except subprocess.CalledProcessError as e:
            print(f"❌ 构建失败: {e}")
            sys.exit(1)
    
    def create_runtime_structure(self):
        """创建运行时目录结构"""
        print("📂 创建运行时目录结构...")
        
        exe_path = self.dist_dir / f"{self.app_name}.exe"
        if not exe_path.exists():
            print("   ⚠️  可执行文件不存在，跳过运行时结构创建")
            return
        
        # 创建img目录（用于存储截图）
        img_dir = self.dist_dir / "img"
        img_dir.mkdir(exist_ok=True)
        print(f"   ✅ 创建图片存储目录: {img_dir}")
        
        # 创建使用说明
        readme_content = f"""# {self.app_name} - 共享剪切板应用程序

## 使用说明

1. 双击 `{self.app_name}.exe` 启动应用程序
2. 应用程序将自动打开浏览器访问 Web 界面
3. 默认访问地址: http://127.0.0.1:8088
4. 截图文件将保存在 `img` 目录中

## 功能特性

- 📋 跨设备剪切板共享
- 📸 屏幕截图功能
- 🌐 Web界面操作
- 🔄 实时同步

## 技术架构

- 后端: Flask Web框架
- 前端: HTML/CSS/JavaScript
- 打包工具: Nuitka
- 图像处理: Pillow (PIL)

## 注意事项

- 首次运行可能需要防火墙权限
- 确保8088端口未被占用
- 支持局域网内多设备访问

---
构建时间: {self.__class__.__name__}
"""
        
        readme_path = self.dist_dir / "README.md"
        readme_path.write_text(readme_content, encoding='utf-8')
        print(f"   ✅ 创建使用说明: {readme_path}")
    
    def build(self):
        """执行完整的构建流程"""
        print("=" * 60)
        print("🚀 Nuitka打包流程启动")
        print("=" * 60)
        
        try:
            self.clean_build_dirs()
            self.install_dependencies()
            self.prepare_resources()
            self.build_executable()
            self.create_runtime_structure()
            
            print("\n" + "=" * 60)
            print("✅ 打包流程完成!")
            print("=" * 60)
            print(f"📦 可执行文件位置: {self.dist_dir / f'{self.app_name}.exe'}")
            print(f"📁 分发目录: {self.dist_dir}")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n❌ 构建过程中发生错误: {e}")
            sys.exit(1)


def main():
    """主函数"""
    # 获取项目根目录
    project_root = Path(__file__).parent.resolve()
    
    print(f"📍 项目根目录: {project_root}")
    
    # 创建构建器并执行构建
    builder = NuitkaBuilder(str(project_root))
    builder.build()


if __name__ == "__main__":
    main()