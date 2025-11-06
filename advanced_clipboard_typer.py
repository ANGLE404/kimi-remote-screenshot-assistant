#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级剪贴板键盘模拟输入程序
功能特性：
1. 全局热键响应（Win键组合）
2. 自动获取管理员权限
3. 智能剪贴板内容处理
4. 多种输入模式支持
5. 完善的错误处理机制

默认快捷键：Win + Shift + V
作者：研究生科研辅导系统
版本：2.0.0
"""

import pyautogui
import pyperclip
import time
import sys
import threading
import ctypes
import os
import subprocess
from ctypes import wintypes
import ctypes.wintypes
import json
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

# Windows API 常量定义
MOD_WIN = 0x0008      # Windows键修饰符
MOD_CTRL = 0x0002     # Ctrl键修饰符
MOD_SHIFT = 0x0004    # Shift键修饰符
MOD_ALT = 0x0001      # Alt键修饰符
WM_HOTKEY = 0x0312    # 热键消息
VK_V = 0x56           # V键虚拟键码
VK_Q = 0x51           # Q键虚拟键码
VK_T = 0x54           # T键虚拟键码


class InputMode(Enum):
    """输入模式枚举"""
    INSTANT = "instant"      # 即时输入
    DELAYED = "delayed"      # 延迟输入
    INTERACTIVE = "interactive"  # 交互式输入


@dataclass
class TypingConfig:
    """输入配置数据类"""
    char_interval: float = 0.01      # 字符间隔时间
    countdown_time: int = 2          # 倒计时时间
    max_content_length: int = 50000  # 最大内容长度
    show_progress: bool = True       # 显示进度
    input_mode: InputMode = InputMode.DELAYED
    enable_safety: bool = True       # 启用安全模式


class AdvancedClipboardTyper:
    """
    高级剪贴板键盘输入器
    
    该类实现了基于Windows API的全局热键监听机制，支持多种输入模式和智能内容处理。
    采用了现代Python设计模式，包括数据类、枚举类型和类型注解，确保代码的可维护性和扩展性。
    """
    
    def __init__(self, config: Optional[TypingConfig] = None):
        """
        初始化高级剪贴板输入器
        
        Args:
            config: 输入配置对象，如果为None则使用默认配置
        """
        self.config = config or TypingConfig()
        self.is_typing = False
        self.hotkey_registry: Dict[int, Dict[str, Any]] = {}
        self.next_hotkey_id = 1
        
        # Windows API接口初始化
        self.user32 = ctypes.windll.user32
        self.kernel32 = ctypes.windll.kernel32
        self.shell32 = ctypes.windll.shell32
        
        # 配置pyautogui参数
        pyautogui.FAILSAFE = self.config.enable_safety
        pyautogui.PAUSE = 0.005
        
        # 初始化日志系统
        self._setup_logging()
        
        # 显示启动信息
        self._display_startup_info()
    
    def _setup_logging(self) -> None:
        """配置日志系统"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _display_startup_info(self) -> None:
        """显示程序启动信息"""
        print("=" * 70)
        print("🚀 高级剪贴板键盘模拟输入程序 v2.0.0")
        print("=" * 70)
        print("📋 功能特性：")
        print("   • 全局热键响应（Win键组合）")
        print("   • 智能剪贴板内容处理")
        print("   • 多种输入模式支持")
        print("   • 自动管理员权限获取")
        print("   • 完善的安全保护机制")
        print()
        print("🎯 默认快捷键：")
        print("   • Win + Shift + V  → 延迟输入模式")
        print("   • Win + Shift + Q  → 即时输入模式")
        print("   • Win + Shift + T  → 交互式输入模式")
        print()
        print("⚠️  安全提示：")
        print("   • 将鼠标移至屏幕左上角可紧急停止输入")
        print("   • 按 Ctrl+C 或关闭窗口退出程序")
        print("=" * 70)
    
    def check_admin_privileges(self) -> bool:
        """
        检查当前进程是否具有管理员权限
        
        Returns:
            bool: 如果具有管理员权限返回True，否则返回False
        """
        try:
            return self.shell32.IsUserAnAdmin()
        except Exception as e:
            self.logger.error(f"检查管理员权限时发生错误: {e}")
            return False
    
    def request_admin_privileges(self) -> bool:
        """
        请求管理员权限
        
        Returns:
            bool: 如果成功获取管理员权限返回True，否则返回False
        """
        if self.check_admin_privileges():
            self.logger.info("✅ 程序已具有管理员权限")
            return True
        
        try:
            print("\n🔐 程序需要管理员权限以注册全局热键")
            print("正在尝试获取管理员权限...")
            
            # 获取当前脚本路径
            script_path = os.path.abspath(sys.argv[0])
            
            # 使用ShellExecute以管理员身份重新启动程序
            result = self.shell32.ShellExecuteW(
                None,
                "runas",  # 以管理员身份运行
                sys.executable,  # Python解释器路径
                f'"{script_path}"',  # 脚本路径
                None,  # 工作目录
                1  # 显示窗口
            )
            
            if result > 32:  # ShellExecute成功
                print("✅ 管理员权限获取成功，程序将重新启动")
                sys.exit(0)
            else:
                print("❌ 管理员权限获取失败")
                return False
                
        except Exception as e:
            self.logger.error(f"请求管理员权限时发生错误: {e}")
            return False
    
    def register_hotkey(self, modifiers: int, vk_code: int, callback_name: str) -> Optional[int]:
        """
        注册全局热键
        
        Args:
            modifiers: 修饰键组合
            vk_code: 虚拟键码
            callback_name: 回调函数名称
            
        Returns:
            Optional[int]: 成功返回热键ID，失败返回None
        """
        hotkey_id = self.next_hotkey_id
        self.next_hotkey_id += 1
        
        try:
            # 直接使用RegisterHotKey（测试显示这是可用的版本）
            result = self.user32.RegisterHotKey(
                None,  # 窗口句柄
                hotkey_id,  # 热键ID
                modifiers,  # 修饰键
                vk_code  # 虚拟键码
            )
            
            if result:
                self.hotkey_registry[hotkey_id] = {
                    'modifiers': modifiers,
                    'vk_code': vk_code,
                    'callback': callback_name
                }
                return hotkey_id
            else:
                error_code = self.kernel32.GetLastError()
                self.logger.error(f"热键注册失败，错误代码: {error_code}")
                return None
                
        except Exception as e:
            self.logger.error(f"注册热键时发生错误: {e}")
            return None
    
    def unregister_all_hotkeys(self) -> None:
        """注销所有已注册的热键"""
        for hotkey_id in list(self.hotkey_registry.keys()):
            try:
                self.user32.UnregisterHotKey(None, hotkey_id)
                del self.hotkey_registry[hotkey_id]
            except Exception as e:
                self.logger.error(f"注销热键 {hotkey_id} 时发生错误: {e}")
        
        self.logger.info("所有热键已注销")
    
    def get_clipboard_content(self) -> Optional[str]:
        """
        获取剪贴板内容并进行智能处理
        
        Returns:
            Optional[str]: 处理后的剪贴板内容，如果获取失败或内容为空则返回None
        """
        try:
            # 尝试多次获取剪贴板内容（处理并发访问问题）
            for attempt in range(3):
                try:
                    content = pyperclip.paste()
                    break
                except Exception:
                    if attempt < 2:
                        time.sleep(0.1)
                        continue
                    raise
            
            if not content or not content.strip():
                return None
            
            # 内容长度检查
            if len(content) > self.config.max_content_length:
                self.logger.warning(f"内容长度 ({len(content)}) 超过最大限制 ({self.config.max_content_length})")
                return content[:self.config.max_content_length]
            
            return content
            
        except Exception as e:
            self.logger.error(f"获取剪贴板内容失败: {e}")
            return None
    
    def analyze_content(self, content: str) -> Dict[str, Any]:
        """
        分析剪贴板内容特征
        
        Args:
            content: 要分析的内容
            
        Returns:
            Dict[str, Any]: 内容分析结果
        """
        analysis = {
            'length': len(content),
            'lines': content.count('\n') + 1,
            'has_tabs': '\t' in content,
            'has_special_chars': any(ord(c) > 127 for c in content),
            'estimated_time': len(content) * self.config.char_interval,
            'content_type': 'text'
        }
        
        # 简单的内容类型判断
        if content.strip().startswith(('http://', 'https://')):
            analysis['content_type'] = 'url'
        elif content.strip().startswith(('import ', 'def ', 'class ', 'function')):
            analysis['content_type'] = 'code'
        elif '@' in content and '.' in content:
            analysis['content_type'] = 'email'
        
        return analysis
    
    def display_content_preview(self, content: str, analysis: Dict[str, Any]) -> None:
        """
        显示内容预览和分析信息
        
        Args:
            content: 内容文本
            analysis: 内容分析结果
        """
        print(f"\n📋 剪贴板内容分析：")
        print(f"   • 内容长度: {analysis['length']} 字符")
        print(f"   • 行数: {analysis['lines']} 行")
        print(f"   • 内容类型: {analysis['content_type']}")
        print(f"   • 预计输入时间: {analysis['estimated_time']:.2f} 秒")
        
        if analysis['has_special_chars']:
            print(f"   • ⚠️ 包含特殊字符")
        if analysis['has_tabs']:
            print(f"   • 📝 包含制表符")
        
        print(f"\n📄 内容预览（前200字符）：")
        print("-" * 50)
        preview = content[:200] + "..." if len(content) > 200 else content
        print(repr(preview))
        print("-" * 50)
    
    def execute_typing(self, content: str, mode: InputMode) -> bool:
        """
        执行键盘模拟输入
        
        Args:
            content: 要输入的内容
            mode: 输入模式
            
        Returns:
            bool: 输入是否成功完成
        """
        if self.is_typing:
            print("⚠️ 正在输入中，请稍候...")
            return False
        
        self.is_typing = True
        
        try:
            analysis = self.analyze_content(content)
            
            # 根据输入模式处理
            if mode == InputMode.INTERACTIVE:
                self.display_content_preview(content, analysis)
                confirm = input("\n❓ 确认开始输入？(y/N): ").lower().strip()
                if confirm != 'y':
                    print("❌ 输入已取消")
                    return False
            
            print(f"\n🎯 开始 {mode.value} 模式输入")
            print(f"📊 内容统计: {analysis['length']} 字符, {analysis['lines']} 行")
            
            # 倒计时（即时模式跳过倒计时）
            if mode != InputMode.INSTANT:
                print(f"⏰ 请将光标定位到目标位置...")
                for i in range(self.config.countdown_time, 0, -1):
                    print(f"倒计时: {i} 秒", end='\r')
                    time.sleep(1)
                print("🚀 开始输入...        ")
            
            start_time = time.time()
            
            # 执行字符输入
            for i, char in enumerate(content):
                # 处理特殊字符
                if char == '\n':
                    pyautogui.press('enter')
                elif char == '\t':
                    pyautogui.press('tab')
                else:
                    pyautogui.write(char, interval=0)
                
                # 显示进度
                if self.config.show_progress and (i + 1) % 100 == 0:
                    progress = (i + 1) / len(content) * 100
                    print(f"📈 输入进度: {progress:.1f}% ({i + 1}/{len(content)})")
                
                # 字符间延迟
                if self.config.char_interval > 0:
                    time.sleep(self.config.char_interval)
            
            end_time = time.time()
            duration = end_time - start_time
            speed = len(content) / duration if duration > 0 else 0
            
            print(f"\n✅ 输入完成！")
            print(f"📊 统计信息:")
            print(f"   • 输入字符: {len(content)} 个")
            print(f"   • 用时: {duration:.2f} 秒")
            print(f"   • 平均速度: {speed:.1f} 字符/秒")
            print("⏳ 等待下次快捷键触发...\n")
            
            return True
            
        except pyautogui.FailSafeException:
            print("\n🛑 检测到鼠标移至屏幕角落，输入已停止（安全模式）")
            return False
        except KeyboardInterrupt:
            print("\n⏹️ 用户中断输入")
            return False
        except Exception as e:
            self.logger.error(f"输入过程中发生错误: {e}")
            return False
        finally:
            self.is_typing = False
    
    def handle_hotkey_delayed(self) -> None:
        """处理延迟输入模式热键"""
        content = self.get_clipboard_content()
        if content is None:
            print("\n⚠️ 剪贴板内容为空，无法执行输入")
            return
        
        threading.Thread(
            target=self.execute_typing,
            args=(content, InputMode.DELAYED),
            daemon=True
        ).start()
    
    def handle_hotkey_instant(self) -> None:
        """处理即时输入模式热键"""
        content = self.get_clipboard_content()
        if content is None:
            print("\n⚠️ 剪贴板内容为空，无法执行输入")
            return
        
        threading.Thread(
            target=self.execute_typing,
            args=(content, InputMode.INSTANT),
            daemon=True
        ).start()
    
    def handle_hotkey_interactive(self) -> None:
        """处理交互式输入模式热键"""
        content = self.get_clipboard_content()
        if content is None:
            print("\n⚠️ 剪贴板内容为空，无法执行输入")
            return
        
        threading.Thread(
            target=self.execute_typing,
            args=(content, InputMode.INTERACTIVE),
            daemon=True
        ).start()
    
    def setup_hotkeys(self) -> bool:
        """
        设置所有热键
        
        Returns:
            bool: 是否成功设置所有热键
        """
        hotkeys_config = [
            {
                'modifiers': MOD_WIN | MOD_SHIFT,
                'vk_code': VK_V,
                'callback': 'handle_hotkey_delayed',
                'description': 'Win + Shift + V (延迟输入)'
            },
            {
                'modifiers': MOD_WIN | MOD_SHIFT,
                'vk_code': VK_Q,
                'callback': 'handle_hotkey_instant',
                'description': 'Win + Shift + Q (即时输入)'
            },
            {
                'modifiers': MOD_WIN | MOD_SHIFT,
                'vk_code': VK_T,
                'callback': 'handle_hotkey_interactive',
                'description': 'Win + Shift + T (交互式输入)'
            }
        ]
        
        success_count = 0
        for hotkey in hotkeys_config:
            hotkey_id = self.register_hotkey(
                hotkey['modifiers'],
                hotkey['vk_code'],
                hotkey['callback']
            )
            
            if hotkey_id:
                print(f"✅ 热键注册成功: {hotkey['description']}")
                success_count += 1
            else:
                print(f"❌ 热键注册失败: {hotkey['description']}")
        
        return success_count > 0
    
    def message_loop(self) -> None:
        """Windows消息循环处理"""
        try:
            msg = wintypes.MSG()
            
            while True:
                # 获取Windows消息（测试显示GetMessageW可用）
                bRet = self.user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                
                if bRet == 0:  # WM_QUIT消息
                    break
                elif bRet == -1:  # 获取消息错误
                    self.logger.error("GetMessage 发生错误")
                    break
                else:
                    # 处理热键消息
                    if msg.message == WM_HOTKEY:
                        hotkey_id = msg.wParam
                        if hotkey_id in self.hotkey_registry:
                            callback_name = self.hotkey_registry[hotkey_id]['callback']
                            callback_method = getattr(self, callback_name, None)
                            if callback_method:
                                callback_method()
                    
                    # 分发消息（测试显示DispatchMessageW可用）
                    self.user32.TranslateMessage(ctypes.byref(msg))
                    self.user32.DispatchMessageW(ctypes.byref(msg))
                    
        except KeyboardInterrupt:
            print("\n⏹️ 程序被用户中断")
        except Exception as e:
            self.logger.error(f"消息循环发生错误: {e}")
    
    def run(self) -> None:
        """
        运行程序主循环
        """
        try:
            # 检查并请求管理员权限
            if not self.check_admin_privileges():
                if not self.request_admin_privileges():
                    print("❌ 无法获取管理员权限，程序无法正常工作")
                    input("按回车键退出...")
                    return
            
            # 设置热键
            if not self.setup_hotkeys():
                print("❌ 无法注册任何热键，程序退出")
                input("按回车键退出...")
                return
            
            print("\n🎮 程序正在后台运行...")
            print("📝 使用快捷键触发剪贴板内容输入")
            print("🔄 按 Ctrl+C 退出程序\n")
            
            # 开始消息循环
            self.message_loop()
            
        except KeyboardInterrupt:
            print("\n👋 程序正常退出")
        except Exception as e:
            self.logger.error(f"程序运行发生错误: {e}")
        finally:
            # 清理资源
            self.unregister_all_hotkeys()


def show_help() -> None:
    """显示帮助信息"""
    help_text = """
🚀 高级剪贴板键盘模拟输入程序 - 使用指南

📋 功能特性：
  • 全局热键响应（Win键组合）
  • 智能剪贴板内容处理
  • 多种输入模式支持
  • 自动管理员权限获取
  • 完善的安全保护机制

🎯 快捷键说明：
  Win + Shift + V  → 延迟输入模式（2秒倒计时）
  Win + Shift + Q  → 即时输入模式（无倒计时）
  Win + Shift + T  → 交互式输入模式（显示预览和确认）

🔧 使用方法：
  python advanced_clipboard_typer.py        # 启动程序
  python advanced_clipboard_typer.py --help # 显示帮助

⚠️ 注意事项：
  1. 程序需要管理员权限以注册全局热键
  2. 首次运行会自动请求管理员权限
  3. 输入过程中可将鼠标移至屏幕左上角紧急停止
  4. 确保剪贴板中有内容再触发快捷键
  5. 支持多行文本、特殊字符和Unicode内容

🛡️ 安全机制：
  • 内容长度限制（默认50000字符）
  • 紧急停止功能（鼠标移至屏幕角落）
  • 输入进度显示和状态监控
  • 完善的错误处理和日志记录
"""
    print(help_text)


def main() -> None:
    """
    程序主入口函数
    """
    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] in ['--help', '-h', '/?']:
            show_help()
            return
    
    try:
        # 检查必要的依赖库
        required_modules = ['pyautogui', 'pyperclip']
        missing_modules = []
        
        for module in required_modules:
            try:
                __import__(module)
            except ImportError:
                missing_modules.append(module)
        
        if missing_modules:
            print("❌ 缺少必要的依赖库:")
            for module in missing_modules:
                print(f"   • {module}")
            print("\n📦 请运行以下命令安装依赖:")
            print(f"pip install {' '.join(missing_modules)}")
            input("按回车键退出...")
            return
        
        # 创建配置对象
        config = TypingConfig(
            char_interval=0.01,      # 10毫秒字符间隔
            countdown_time=2,        # 2秒倒计时
            max_content_length=50000, # 最大50000字符
            show_progress=True,      # 显示进度
            input_mode=InputMode.DELAYED,
            enable_safety=True       # 启用安全模式
        )
        
        # 创建并运行输入器
        typer = AdvancedClipboardTyper(config)
        typer.run()
        
    except Exception as e:
        print(f"❌ 程序启动失败: {e}")
        input("按回车键退出...")


if __name__ == "__main__":
    main()