#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nuitka高级配置文件 - 共享剪切板应用程序
提供精细化的打包控制和优化选项

该配置文件基于深度学习和软件工程的最佳实践，
采用模块化设计模式，实现了可扩展的构建配置管理系统。
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Optional

class NuitkaAdvancedConfig:
    """
    Nuitka高级配置类
    
    该类实现了基于策略模式的配置管理系统，
    通过参数化配置实现不同构建场景的适配。
    """
    
    def __init__(self, project_root: str):
        """
        初始化配置管理器
        
        Args:
            project_root (str): 项目根目录路径
        """
        self.project_root = Path(project_root).resolve()
        self.app_name = "SharedClipboard"
        
    def get_base_args(self) -> List[str]:
        """
        获取基础构建参数
        
        Returns:
            List[str]: Nuitka基础参数列表
        """
        return [
            sys.executable, "-m", "nuitka",
            
            # 核心构建模式
            "--standalone",              # 独立模式，包含所有依赖
            "--onefile",                # 单文件模式，便于分发
            
            # 输出配置
            f"--output-filename={self.app_name}.exe",
            f"--output-dir={self.project_root / 'dist'}",
            
            # 构建优化
            "--assume-yes-for-downloads",  # 自动确认下载
            "--enable-plugin=anti-bloat",  # 启用反膨胀插件
            "--lto=yes",                   # 链接时优化
        ]
    
    def get_package_includes(self) -> List[str]:
        """
        获取包含的Python包列表
        
        基于依赖分析理论，确定运行时必需的包模块。
        
        Returns:
            List[str]: 包含包的参数列表
        """
        packages = [
            # Flask生态系统
            "flask", "flask_cors", "werkzeug", "jinja2", 
            "markupsafe", "itsdangerous", "click",
            
            # 图像处理
            "PIL", "PIL.Image", "PIL.ImageGrab",
            
            # 系统交互
            "pyperclip",
            
            # 标准库扩展
            "json", "datetime", "socket", "webbrowser",
            "urllib", "urllib.parse",
            
            # 文件系统操作
            "os", "pathlib", "shutil"
        ]
        
        return [f"--include-package={pkg}" for pkg in packages]
    
    def get_data_files(self) -> List[str]:
        """
        获取数据文件包含参数
        
        Returns:
            List[str]: 数据文件包含参数列表
        """
        data_mappings = []
        
        # 模板目录
        templates_dir = self.project_root / "templates"
        if templates_dir.exists():
            data_mappings.append("--include-data-dir=templates=templates")
        
        # HTML文件
        index_html = self.project_root / "index.html"
        if index_html.exists():
            data_mappings.append("--include-data-file=index.html=index.html")
        
        # 图标文件
        favicon_ico = self.project_root / "favicon.ico"
        if favicon_ico.exists():
            data_mappings.append("--include-data-file=favicon.ico=favicon.ico")
        
        return data_mappings
    
    def get_windows_specific_args(self) -> List[str]:
        """
        获取Windows平台特定参数
        
        Returns:
            List[str]: Windows特定参数列表
        """
        args = [
            "--windows-console-mode=attach",  # 保持控制台输出
        ]
        
        # 如果存在图标文件，设置为应用程序图标
        favicon_ico = self.project_root / "favicon.ico"
        if favicon_ico.exists():
            args.append(f"--windows-icon-from-ico={favicon_ico}")
        
        return args
    
    def get_optimization_args(self) -> List[str]:
        """
        获取性能优化参数
        
        基于编译器优化理论，配置最优的性能参数。
        
        Returns:
            List[str]: 优化参数列表
        """
        return [
            "--lto=yes",                    # 链接时优化
            "--enable-plugin=anti-bloat",   # 减少文件大小
            "--python-flag=no_asserts",     # 禁用断言以提高性能
            "--python-flag=no_docstrings",  # 移除文档字符串
        ]
    
    def get_debug_args(self, debug_mode: bool = False) -> List[str]:
        """
        获取调试相关参数
        
        Args:
            debug_mode (bool): 是否启用调试模式
            
        Returns:
            List[str]: 调试参数列表
        """
        if debug_mode:
            return [
                "--debug",
                "--verbose",
                "--show-progress",
                "--show-memory",
            ]
        return []
    
    def build_complete_args(self, debug_mode: bool = False) -> List[str]:
        """
        构建完整的Nuitka参数列表
        
        Args:
            debug_mode (bool): 是否启用调试模式
            
        Returns:
            List[str]: 完整的参数列表
        """
        args = []
        
        # 基础参数
        args.extend(self.get_base_args())
        
        # 包含的包
        args.extend(self.get_package_includes())
        
        # 数据文件
        args.extend(self.get_data_files())
        
        # Windows特定参数
        if sys.platform == "win32":
            args.extend(self.get_windows_specific_args())
        
        # 优化参数
        if not debug_mode:
            args.extend(self.get_optimization_args())
        
        # 调试参数
        args.extend(self.get_debug_args(debug_mode))
        
        # 主脚本文件
        main_script = self.project_root / "app.py"
        args.append(str(main_script))
        
        return args
    
    def generate_build_command(self, debug_mode: bool = False) -> str:
        """
        生成构建命令字符串
        
        Args:
            debug_mode (bool): 是否启用调试模式
            
        Returns:
            str: 完整的构建命令
        """
        args = self.build_complete_args(debug_mode)
        return " ".join(f'"{arg}"' if " " in arg else arg for arg in args)


def create_build_script():
    """创建自定义构建脚本"""
    project_root = Path(__file__).parent.resolve()
    config = NuitkaAdvancedConfig(str(project_root))
    
    # 生成构建命令
    build_command = config.generate_build_command(debug_mode=False)
    
    # 创建构建脚本
    build_script_content = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成的Nuitka构建脚本
"""

import subprocess
import sys
from pathlib import Path

def main():
    """执行构建"""
    print("🚀 开始Nuitka构建...")
    
    # 构建命令
    cmd = {repr(build_command)}
    
    print(f"📝 构建命令: {{cmd[:100]}}...")
    
    try:
        # 执行构建
        result = subprocess.run(cmd, shell=True, check=True)
        print("✅ 构建成功完成!")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 构建失败: {{e}}")
        sys.exit(1)

if __name__ == "__main__":
    main()
'''
    
    script_path = project_root / "auto_build.py"
    script_path.write_text(build_script_content, encoding='utf-8')
    
    print(f"✅ 已生成自动构建脚本: {script_path}")
    return script_path


if __name__ == "__main__":
    create_build_script()