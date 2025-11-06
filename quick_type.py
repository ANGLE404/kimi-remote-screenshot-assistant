#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速键盘输入程序（热键版本）
功能：程序后台运行，按下快捷键触发剪贴板内容的键盘模拟输入
默认快捷键：Ctrl+Shift+Q
使用方法：python quick_type.py
"""

import pyautogui
import pyperclip
import time
import sys
import threading
import os

# 尝试导入不同的键盘监听库
try:
    from pynput import keyboard
    from pynput.keyboard import Key, Listener
    KEYBOARD_LIB = 'pynput'
except ImportError:
    try:
        import keyboard as kb
        KEYBOARD_LIB = 'keyboard'
    except ImportError:
        KEYBOARD_LIB = None


class ClipboardTyper:
    """
    剪贴板键盘输入器类
    实现热键监听和自动输入功能
    """
    
    def __init__(self, hotkey_combination=None):
        """
        初始化输入器
        
        Args:
            hotkey_combination: 热键组合，默认为 Ctrl+Shift+Q
        """
        # 默认热键组合：Ctrl+Shift+Q
        # 支持左右Ctrl和Shift键
        self.ctrl_keys = {Key.ctrl, Key.ctrl_l, Key.ctrl_r}
        self.shift_keys = {Key.shift, Key.shift_l, Key.shift_r}
        self.q_keys = {keyboard.KeyCode.from_char('q'), keyboard.KeyCode.from_char('Q')}
        
        self.current_keys = set()
        self.is_typing = False
        self.typing_delay = 0.01  # 字符间延迟时间
        self.countdown_time = 2   # 倒计时时间
        
        # 配置pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.005
        
        print("=" * 60)
        print("快速键盘输入程序已启动")
        print("=" * 60)
        print("默认快捷键：Ctrl + Shift + Q")
        print("功能：按下快捷键后自动输入剪贴板内容")
        print("安全提示：将鼠标移至屏幕左上角可紧急停止输入")
        print("退出程序：按 Ctrl + C 或关闭窗口")
        print("=" * 60)
    
    def get_clipboard_content(self):
        """
        获取剪贴板内容
        
        Returns:
            str: 剪贴板内容，如果为空则返回None
        """
        try:
            content = pyperclip.paste()
            if not content or not content.strip():
                return None
            return content
        except Exception as e:
            print(f"获取剪贴板内容失败: {str(e)}")
            return None
    
    def type_content(self, content):
        """
        执行键盘模拟输入
        
        Args:
            content (str): 要输入的内容
        """
        if self.is_typing:
            print("正在输入中，请稍候...")
            return
        
        self.is_typing = True
        
        try:
            print(f"\n检测到快捷键触发！")
            print(f"准备输入内容（{len(content)} 个字符）")
            
            # 倒计时
            print(f"请将光标定位到目标位置...")
            for i in range(self.countdown_time, 0, -1):
                print(f"倒计时: {i} 秒", end='\r')
                time.sleep(1)
            print("开始输入...        ")
            
            start_time = time.time()
            
            # 逐字符输入
            for i, char in enumerate(content):
                if char == '\n':
                    pyautogui.press('enter')
                elif char == '\t':
                    pyautogui.press('tab')
                else:
                    pyautogui.write(char, interval=0)
                
                # 显示进度（每50个字符）
                if (i + 1) % 50 == 0:
                    progress = (i + 1) / len(content) * 100
                    print(f"输入进度: {progress:.1f}% ({i + 1}/{len(content)})")
                
                # 字符间延迟
                if self.typing_delay > 0:
                    time.sleep(self.typing_delay)
            
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"\n✓ 输入完成！")
            print(f"共输入 {len(content)} 个字符，用时 {duration:.2f} 秒")
            print(f"平均速度: {len(content)/duration:.1f} 字符/秒")
            print("等待下次快捷键触发...\n")
            
        except pyautogui.FailSafeException:
            print("\n检测到鼠标移至屏幕角落，输入已停止（安全模式）")
        except Exception as e:
            print(f"\n输入过程中发生错误: {str(e)}")
        finally:
            self.is_typing = False
    
    def check_hotkey_combination(self):
        """
        检查当前按键是否匹配热键组合 Ctrl+Shift+Q
        
        Returns:
            bool: 是否匹配热键组合
        """
        # 检查是否有Ctrl键被按下
        has_ctrl = any(key in self.current_keys for key in self.ctrl_keys)
        # 检查是否有Shift键被按下
        has_shift = any(key in self.current_keys for key in self.shift_keys)
        # 检查是否有Q键被按下
        has_q = any(key in self.current_keys for key in self.q_keys)
        
        return has_ctrl and has_shift and has_q
    
    def on_key_press(self, key):
        """
        按键按下事件处理
        
        Args:
            key: 按下的键
        """
        # 添加调试信息（可以注释掉以减少输出）
        # print(f"按键按下: {key}")
        
        self.current_keys.add(key)
        
        # 检查是否按下了热键组合
        if self.check_hotkey_combination():
            print("检测到热键组合 Ctrl+Shift+Q！")
            # 获取剪贴板内容
            content = self.get_clipboard_content()
            
            if content is None:
                print("\n剪贴板内容为空，无法执行输入")
                return
            
            # 在新线程中执行输入，避免阻塞键盘监听
            threading.Thread(
                target=self.type_content, 
                args=(content,), 
                daemon=True
            ).start()
    
    def on_key_release(self, key):
        """
        按键释放事件处理
        
        Args:
            key: 释放的键
        """
        # 添加调试信息（可以注释掉以减少输出）
        # print(f"按键释放: {key}")
        try:
            self.current_keys.discard(key)
            # print(f"释放后按键集合: {self.current_keys}")
        except KeyError:
            pass
    
    def start_listening(self):
        """
        开始监听键盘事件
        """
        try:
            with Listener(
                on_press=self.on_key_press,
                on_release=self.on_key_release
            ) as listener:
                listener.join()
        except KeyboardInterrupt:
            print("\n程序被用户中断")
        except Exception as e:
            print(f"\n键盘监听发生错误: {str(e)}")
    
    def run(self):
        """
        运行程序主循环
        """
        try:
            print("程序正在后台运行，按 Ctrl+Shift+Q 触发输入...")
            print("按 Ctrl+C 退出程序\n")
            self.start_listening()
        except KeyboardInterrupt:
            print("\n程序退出")
        except Exception as e:
            print(f"\n程序运行错误: {str(e)}")


def show_help():
    """
    显示帮助信息
    """
    help_text = """
快速键盘输入程序 - 使用说明

功能：
  - 程序在后台运行，监听快捷键
  - 按下 Ctrl+Shift+Q 触发剪贴板内容输入
  - 支持多行文本、特殊字符输入
  - 内置安全机制防止误操作

使用方法：
  python quick_type.py              # 启动程序
  python quick_type.py --help       # 显示帮助

快捷键：
  Ctrl + Shift + Q                  # 触发输入
  Ctrl + C                          # 退出程序
  鼠标移至屏幕左上角                # 紧急停止输入

注意事项：
  1. 程序启动后会在后台运行
  2. 按下快捷键后有2秒倒计时，请及时定位光标
  3. 输入过程中可通过鼠标移至屏幕角落紧急停止
  4. 确保剪贴板中有内容再触发快捷键
"""
    print(help_text)


def main():
    """
    主函数：程序入口点
    """
    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] in ['--help', '-h', '/?']:
            show_help()
            return
    
    try:
        # 检查必要的库
        import pynput
    except ImportError:
        print("错误：缺少必要的库 pynput")
        print("请运行以下命令安装：")
        print("pip install pynput")
        input("按回车键退出...")
        return
    
    # 创建并运行输入器
    typer = ClipboardTyper()
    typer.run()


if __name__ == "__main__":
    main()