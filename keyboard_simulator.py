#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
键盘模拟输入程序
功能：从剪贴板获取文本内容并通过键盘模拟方式进行输入
作者：研究生科研辅导系统
版本：1.0.0
"""

import pyautogui
import pyperclip
import time
import sys
import threading
from typing import Optional, Union


class KeyboardSimulator:
    """
    键盘模拟器类
    
    该类实现了从系统剪贴板获取文本内容并通过键盘模拟输入的核心功能。
    采用了面向对象的设计模式，提供了灵活的配置参数和错误处理机制。
    """
    
    def __init__(self, 
                 typing_interval: float = 0.05,
                 delay_before_typing: float = 3.0,
                 fail_safe: bool = True):
        """
        初始化键盘模拟器
        
        Args:
            typing_interval (float): 字符间输入间隔时间（秒），默认0.05秒
            delay_before_typing (float): 开始输入前的延迟时间（秒），默认3秒
            fail_safe (bool): 是否启用安全模式（鼠标移至屏幕角落可中断），默认True
        """
        self.typing_interval = typing_interval
        self.delay_before_typing = delay_before_typing
        
        # 配置pyautogui安全设置
        pyautogui.FAILSAFE = fail_safe
        pyautogui.PAUSE = 0.01  # 设置操作间最小间隔
        
        # 状态标志
        self._is_typing = False
        self._stop_typing = False
    
    def get_clipboard_content(self) -> Optional[str]:
        """
        获取剪贴板内容
        
        Returns:
            Optional[str]: 剪贴板中的文本内容，如果获取失败则返回None
        """
        try:
            content = pyperclip.paste()
            if not content:
                print("警告：剪贴板内容为空")
                return None
            return content
        except Exception as e:
            print(f"错误：无法获取剪贴板内容 - {str(e)}")
            return None
    
    def validate_content(self, content: str) -> bool:
        """
        验证内容是否适合键盘输入
        
        Args:
            content (str): 待验证的文本内容
            
        Returns:
            bool: 内容是否有效
        """
        if not isinstance(content, str):
            print("错误：内容必须是字符串类型")
            return False
        
        if len(content.strip()) == 0:
            print("错误：内容不能为空")
            return False
        
        # 检查内容长度（防止意外输入过长内容）
        if len(content) > 10000:
            print(f"警告：内容长度为{len(content)}字符，可能过长")
            response = input("是否继续？(y/N): ").lower()
            return response == 'y'
        
        return True
    
    def countdown_timer(self, seconds: int) -> None:
        """
        倒计时提示
        
        Args:
            seconds (int): 倒计时秒数
        """
        print(f"\n准备开始输入，请将光标定位到目标位置...")
        for i in range(seconds, 0, -1):
            print(f"倒计时: {i} 秒", end='\r')
            time.sleep(1)
        print("开始输入...        ")
    
    def simulate_typing(self, text: str, show_progress: bool = True) -> bool:
        """
        模拟键盘输入文本
        
        Args:
            text (str): 要输入的文本内容
            show_progress (bool): 是否显示输入进度
            
        Returns:
            bool: 输入是否成功完成
        """
        if not self.validate_content(text):
            return False
        
        self._is_typing = True
        self._stop_typing = False
        
        try:
            # 倒计时
            self.countdown_timer(int(self.delay_before_typing))
            
            total_chars = len(text)
            
            for i, char in enumerate(text):
                if self._stop_typing:
                    print("\n输入已被用户中断")
                    return False
                
                # 处理特殊字符
                if char == '\n':
                    pyautogui.press('enter')
                elif char == '\t':
                    pyautogui.press('tab')
                else:
                    # 对于普通字符，直接输入
                    pyautogui.write(char, interval=0)
                
                # 显示进度
                if show_progress and (i + 1) % 50 == 0:
                    progress = (i + 1) / total_chars * 100
                    print(f"输入进度: {progress:.1f}% ({i + 1}/{total_chars})")
                
                # 字符间延迟
                if self.typing_interval > 0:
                    time.sleep(self.typing_interval)
            
            print(f"\n输入完成！共输入 {total_chars} 个字符")
            return True
            
        except pyautogui.FailSafeException:
            print("\n检测到鼠标移至屏幕角落，输入已停止（安全模式）")
            return False
        except KeyboardInterrupt:
            print("\n用户中断输入")
            return False
        except Exception as e:
            print(f"\n输入过程中发生错误: {str(e)}")
            return False
        finally:
            self._is_typing = False
    
    def stop_typing(self) -> None:
        """
        停止当前的输入操作
        """
        self._stop_typing = True
    
    def is_typing(self) -> bool:
        """
        检查是否正在输入
        
        Returns:
            bool: 是否正在输入状态
        """
        return self._is_typing
    
    def run_interactive_mode(self) -> None:
        """
        运行交互模式
        """
        print("=" * 60)
        print("键盘模拟输入程序")
        print("=" * 60)
        print("功能：从剪贴板获取内容并模拟键盘输入")
        print("安全提示：将鼠标移至屏幕左上角可紧急停止输入")
        print("=" * 60)
        
        while True:
            print("\n请选择操作：")
            print("1. 开始输入剪贴板内容")
            print("2. 预览剪贴板内容")
            print("3. 设置输入参数")
            print("4. 退出程序")
            
            choice = input("\n请输入选项 (1-4): ").strip()
            
            if choice == '1':
                self.execute_clipboard_typing()
            elif choice == '2':
                self.preview_clipboard()
            elif choice == '3':
                self.configure_settings()
            elif choice == '4':
                print("程序退出")
                break
            else:
                print("无效选项，请重新选择")
    
    def execute_clipboard_typing(self) -> None:
        """
        执行剪贴板内容输入
        """
        content = self.get_clipboard_content()
        if content is None:
            return
        
        print(f"\n剪贴板内容预览（前100字符）:")
        print("-" * 50)
        preview = content[:100] + "..." if len(content) > 100 else content
        print(repr(preview))
        print("-" * 50)
        print(f"总字符数: {len(content)}")
        
        confirm = input("\n确认开始输入？(y/N): ").lower()
        if confirm != 'y':
            print("操作已取消")
            return
        
        success = self.simulate_typing(content)
        if success:
            print("✓ 输入任务完成")
        else:
            print("✗ 输入任务未完成")
    
    def preview_clipboard(self) -> None:
        """
        预览剪贴板内容
        """
        content = self.get_clipboard_content()
        if content is None:
            return
        
        print(f"\n剪贴板完整内容:")
        print("=" * 60)
        print(content)
        print("=" * 60)
        print(f"字符统计: 总计 {len(content)} 字符")
        print(f"行数统计: {content.count(chr(10)) + 1} 行")
    
    def configure_settings(self) -> None:
        """
        配置输入参数
        """
        print(f"\n当前设置:")
        print(f"字符间隔: {self.typing_interval} 秒")
        print(f"开始延迟: {self.delay_before_typing} 秒")
        print(f"安全模式: {'开启' if pyautogui.FAILSAFE else '关闭'}")
        
        try:
            new_interval = input(f"\n输入新的字符间隔时间（当前: {self.typing_interval}秒，直接回车保持不变）: ").strip()
            if new_interval:
                self.typing_interval = max(0, float(new_interval))
            
            new_delay = input(f"输入新的开始延迟时间（当前: {self.delay_before_typing}秒，直接回车保持不变）: ").strip()
            if new_delay:
                self.delay_before_typing = max(1, float(new_delay))
            
            print("设置已更新")
        except ValueError:
            print("输入格式错误，设置未更改")


def main():
    """
    主函数：程序入口点
    """
    try:
        # 检查必要的库是否已安装
        import pyautogui
        import pyperclip
    except ImportError as e:
        print(f"错误：缺少必要的库 - {str(e)}")
        print("请运行以下命令安装依赖:")
        print("pip install pyautogui pyperclip")
        sys.exit(1)
    
    # 创建键盘模拟器实例
    simulator = KeyboardSimulator(
        typing_interval=0.05,  # 50毫秒字符间隔
        delay_before_typing=3.0,  # 3秒准备时间
        fail_safe=True  # 启用安全模式
    )
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] == '--auto':
            # 自动模式：直接输入剪贴板内容
            content = simulator.get_clipboard_content()
            if content:
                simulator.simulate_typing(content)
            else:
                print("剪贴板内容为空，程序退出")
        elif sys.argv[1] == '--help':
            print("使用方法:")
            print("python keyboard_simulator.py          # 交互模式")
            print("python keyboard_simulator.py --auto   # 自动模式")
            print("python keyboard_simulator.py --help   # 显示帮助")
    else:
        # 交互模式
        simulator.run_interactive_mode()


if __name__ == "__main__":
    main()