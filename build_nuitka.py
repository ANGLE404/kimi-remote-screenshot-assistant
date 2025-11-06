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
import stat
import time
from pathlib import Path
import platform

# 尝试导入psutil用于进程管理
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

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
    
    def _kill_process_using_file(self, file_path):
        """查找并关闭使用该文件的进程"""
        if not HAS_PSUTIL:
            return  # psutil不可用，跳过进程管理
        
        try:
            file_path = str(file_path)
            for proc in psutil.process_iter(['pid', 'name', 'open_files']):
                try:
                    for open_file in proc.open_files():
                        if open_file.path.lower() == file_path.lower():
                            print(f"   🔍 发现进程 [{proc.name()} (PID: {proc.pid})] 正在使用: {file_path}")
                            try:
                                proc.kill()
                                proc.wait(timeout=3)
                                print(f"   ✅ 已终止进程: {proc.name()} (PID: {proc.pid})")
                            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired) as e:
                                print(f"   ⚠️  无法终止进程: {e}")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
        except Exception as e:
            print(f"   ⚠️  检查进程时出错: {e}")
    
    def _find_locked_files(self, directory):
        """递归查找目录中被锁定的文件"""
        locked_files = []
        try:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        # 尝试打开文件来检测是否被锁定
                        with open(file_path, 'r+b'):
                            pass
                    except (PermissionError, OSError):
                        locked_files.append(file_path)
        except Exception as e:
            print(f"   ⚠️  扫描文件时出错: {e}")
        return locked_files
    
    def _handle_remove_readonly(self, func, path, exc):
        """处理只读文件删除"""
        try:
            if not os.access(path, os.W_OK):
                # 尝试修改权限
                os.chmod(path, stat.S_IWUSR | stat.S_IREAD)
                time.sleep(0.1)
                func(path)
            else:
                func(path)
        except Exception as e:
            print(f"   ⚠️  权限修改失败 {path}: {e}")

    def clean_build_dirs(self):
        """清理构建目录 - 增强版，包含进程管理和权限处理"""
        print("🧹 清理构建目录...")
        
        # 清理主要构建输出目录
        for dir_path in [self.build_dir, self.dist_dir]:
            if dir_path.exists():
                print(f"\n   📁 处理目录: {dir_path}")
                
                # 第一步：检测并关闭锁定的文件所属的进程
                locked_files = self._find_locked_files(str(dir_path))
                if locked_files:
                    print(f"   🔒 发现 {len(locked_files)} 个被锁定的文件，尝试释放...")
                    for locked_file in locked_files:
                        self._kill_process_using_file(locked_file)
                
                # 第二步：等待进程完全关闭
                if locked_files:
                    time.sleep(2)
                
                # 第三步：尝试删除目录（多次重试）
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        # 首先尝试递归修改所有文件权限
                        for root, dirs, files in os.walk(str(dir_path)):
                            for file in files:
                                file_path = os.path.join(root, file)
                                try:
                                    os.chmod(file_path, stat.S_IWUSR | stat.S_IREAD)
                                except Exception:
                                    pass
                            for dirname in dirs:
                                dir_inner = os.path.join(root, dirname)
                                try:
                                    os.chmod(dir_inner, stat.S_IWUSR | stat.S_IREAD | stat.S_IXUSR)
                                except Exception:
                                    pass
                        
                        # 尝试删除目录
                        shutil.rmtree(str(dir_path), onerror=self._handle_remove_readonly)
                        print(f"   ✅ 已删除: {dir_path}")
                        break
                        
                    except Exception as e:
                        if attempt < max_retries - 1:
                            print(f"   ⚠️  第 {attempt + 1} 次删除失败: {e}")
                            print(f"   ⏳ 等待 {2 ** attempt} 秒后重试...")
                            time.sleep(2 ** attempt)  # 指数退避
                        else:
                            print(f"   ❌ 最终删除失败 {dir_path}: {e}")
                            print(f"   💡 提示: 请手动删除该目录或检查文件是否被其他程序占用")
        
        # 清理缓存文件和中间文件
        cache_dirs = [
            self.project_root / "__pycache__",
            self.project_root / ".nuitka",
            self.project_root / ".build"
        ]
        
        for cache_dir in cache_dirs:
            if cache_dir.exists():
                try:
                    shutil.rmtree(str(cache_dir), onerror=self._handle_remove_readonly)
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
        
        # 检查psutil是否已安装（用于进程管理）
        if not HAS_PSUTIL:
            print("   📥 安装psutil（用于增强的文件清理）...")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "psutil"], check=True)
                print("   ✅ psutil已安装")
            except Exception as e:
                print(f"   ⚠️  psutil安装失败: {e}，将使用基础清理模式")
        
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
            "favicon.ico": "favicon.ico",
            "tool": "tool"  # Python包目录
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
        print("   目标: 生成完整单文件EXE（包含所有资源）")
        print(f"   输出路径: {self.dist_dir}")
        
        # 构建Nuitka命令参数
        nuitka_args = [
            sys.executable, "-m", "nuitka",
            
            # 基本配置 - 独立模式，包含所有依赖
            "--standalone",  # 独立模式，包含所有依赖
            "--onefile",     # 单文件模式，将所有依赖和资源打包到一个EXE中
            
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
            "--include-package=PIL.Image",
            "--include-package=PIL.ImageGrab",
            "--include-package=pyperclip",
            "--include-package=qrcode",      # 二维码生成
            "--include-package=colorama",    # 终端彩色输出
            
            # 确保标准库网络模块被完整包含（可能被anti-bloat插件移除）
            "--include-module=urllib",
            "--include-module=http",
            "--include-module=http.client",
            "--include-module=socket",
            
            # ========== 包含所有数据文件和文件夹 ==========
            # 模板和静态文件
            "--include-data-dir=templates=templates",
            "--include-data-file=index.html=index.html",
            
            # 工具模块和其他Python模块
            "--include-data-file=htmlText.py=htmlText.py",
            "--include-package=tool",  # tool目录作为Python包处理
            
            # 注意: img目录由应用程序在运行时创建，不需要在打包时包含
            
            # 包含favicon（如果存在）
            "--include-data-file=favicon.ico=favicon.ico" if (self.project_root / "favicon.ico").exists() else "",
            
            # Windows特定配置
            "--windows-console-mode=force",  # 强制显示控制台窗口（解决直接启动时无控制台问题）
            "--windows-icon-from-ico=favicon.ico" if (self.project_root / "favicon.ico").exists() else "",
            
            # 性能优化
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
            
            print("\n" + "=" * 60)
            print("📺 开始显示构建输出（实时显示）...")
            print("=" * 60 + "\n")
            
            # 执行构建，实时显示输出
            result = subprocess.run(nuitka_args, cwd=self.project_root, check=True, env=env)
            
            print("\n" + "=" * 60)
            print("✅ 构建成功完成!")
            print("=" * 60)
            
            # 检查输出文件（--onefile模式：单个exe文件）
            exe_path = self.dist_dir / f"{self.app_name}.exe"
            
            if exe_path.exists() and exe_path.is_file():
                file_size = exe_path.stat().st_size / (1024 * 1024)  # MB
                print(f"\n✨ 完整单文件EXE已生成:")
                print(f"   📦 路径: {exe_path}")
                print(f"   📏 大小: {file_size:.2f} MB")
                print(f"   ✓ 类型: 单文件可执行程序（包含所有依赖和资源）")
                print(f"   ✓ 包含文件: templates/ + tool/ + htmlText.py + index.html 等")
                print(f"   ✓ 说明: img/目录在运行时由应用程序自动创建")
            else:
                print("   ⚠️  错误: 未找到预期的可执行文件")
                print(f"   检查路径: {exe_path}")
                print(f"   💡 提示: 检查磁盘空间是否充足，编译是否出错")
                sys.exit(1)
                
        except subprocess.CalledProcessError as e:
            print(f"\n❌ 构建失败: {e}")
            sys.exit(1)
    
    def create_runtime_structure(self):
        """为打包后的应用创建辅助目录"""
        print("📂 创建运行时辅助目录...")
        
        # 查找exe文件位置（--onefile模式）
        exe_path = self.dist_dir / f"{self.app_name}.exe"
        
        if not exe_path.exists() or exe_path.is_dir():
            print("   ⚠️  未找到可执行文件，跳过辅助目录创建")
            return
        
        # 在exe所在目录创建img目录（用于存储截图）
        app_base_dir = self.dist_dir
        img_dir = app_base_dir / "img"
        img_dir.mkdir(exist_ok=True)
        print(f"   ✅ 创建辅助目录: {img_dir}")
        
        # 创建使用说明（--onefile单文件模式）
        exe_location = f"{self.app_name}.exe"
        img_location = "img"
        
        readme_content = f"""# {self.app_name} - 共享剪切板应用程序

## 使用说明

1. 双击 `{exe_location}` 启动应用程序
2. 应用程序将在终端窗口中显示启动日志
3. 浏览器将自动打开并访问 Web 界面
4. 默认访问地址: http://127.0.0.1:8088
5. 截图文件将自动保存在 `{img_location}` 目录中
6. 关闭终端窗口可停止应用程序

## 功能特性

- 📋 跨设备剪切板共享
- 📸 屏幕截图功能
- 🌐 Web界面操作
- 🔄 实时同步
- 📺 控制台日志显示

## 技术架构

- 后端: Flask Web框架
- 前端: HTML/CSS/JavaScript
- 打包工具: Nuitka
- 图像处理: Pillow (PIL)
- 运行模式: 终端应用（带持久化控制台窗口）

## 注意事项

- 首次运行可能需要防火墙权限
- 确保8088端口未被占用
- 支持局域网内多设备访问
- 关闭控制台窗口将停止应用运行
- 可以通过控制台中的 CTRL+C 快速停止应用

## 目录结构（--onedir模式）

```
dist/
├── SharedClipboard.dist/
│   ├── SharedClipboard.exe      (应用可执行文件)
│   ├── templates/               (Web界面模板)
│   ├── index.html               (主页面)
│   ├── img/                     (截图存储目录)
│   └── ... (依赖库文件)
└── README.md                     (本文档)
```

---
Nuitka打包 | 终端应用
"""
        
        readme_path = self.dist_dir / "README.md"
        readme_path.write_text(readme_content, encoding='utf-8')
        print(f"   ✅ 创建使用说明: {readme_path}")
    
    def build(self):
        """执行完整的构建流程"""
        print("=" * 70)
        print("🚀 Nuitka打包流程启动")
        print("=" * 70)
        
        try:
            self.clean_build_dirs()
            self.install_dependencies()
            self.prepare_resources()
            self.build_executable()
            self.create_runtime_structure()
            
            print("\n" + "=" * 70)
            print("🎉 打包流程完成!")
            print("=" * 70)
            exe_file = self.dist_dir / f'{self.app_name}.exe'
            print(f"\n✅ 单文件EXE已成功生成:")
            print(f"   📦 文件位置: {exe_file}")
            print(f"   📁 所在目录: {self.dist_dir}")
            print("\n📋 文件详情:")
            if exe_file.exists():
                size_mb = exe_file.stat().st_size / (1024 * 1024)
                print(f"   大小: {size_mb:.2f} MB")
                print(f"   类型: 单文件可执行程序 ✓")
            print("\n" + "=" * 70)
            
        except Exception as e:
            print(f"\n❌ 构建过程中发生错误: {e}")
            print("=" * 70)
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