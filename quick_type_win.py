#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows版快速键盘输入程序
使用Windows API实现全局热键监听
默认快捷键：Ctrl+Shift+Q
"""

import pyautogui
import pyperclip
import time
import sys
import threading
import ctypes
from ctypes import wintypes
import ctypes.wintypes

# Windows API 常量
MOD_CTRL = 0x0002
MOD_SHIFT = 0x0004
WM_HOTKEY = 0x0312
VK_Q = 0x51

class WindowsClipboardTyper:
    """
    Windows版剪贴板键盘输入器
    使用Windows RegisterHotKey API实现全局热键
    """
    
    def __init__(self):
        self.is_typing = False
        self.typing_delay = 0.01
        self.countdown_time = 2
        self.hotkey_id = 1
        
        # 配置pyautogui
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.005
        
        # Windows API函数
        self.user32 = ctypes.windll.user32
        self.kernel32 = ctypes.windll.kernel32
        
        print("=" * 60)
        print("Windows版快速键盘输入程序已启动")
        print("=" * 60)
        print("快捷键：Ctrl + Shift + Q")
        print("功能：按下快捷键后自动输入剪贴板内容")
        print("安全提示：将鼠标移至屏幕左上角可紧急停止输入")
        print("退出程序：按 Ctrl + C 或关闭窗口")
        print("=" * 60)
    
    def register_hotkey(self):
        """注册全局热键"""
        try:
            # 注册 Ctrl+Shift+Q
            result = self.user32.RegisterHotKeyW(
                None,  # 窗口句柄
                self.hotkey_id,  # 热键ID
                MOD_CTRL | MOD_SHIFT,  # 修饰键
                VK_Q  # 虚拟键码 Q
            )
            
            if result:
                print("热键注册成功：Ctrl + Shift + Q")
                return True
            else:
                print("热键注册失败，可能已被其他程序占用")
                return False
        except Exception as e:
            print(f"热键注册错误: {e}")
            return False
    
    def unregister_hotkey(self):
        """注销热键"""
        try:
            self.user32.UnregisterHotKey(None, self.hotkey_id)
            print("热键已注销")
        except Exception as e:
            print(f"热键注销错误: {e}")
    
    def get_clipboard_content(self):
        """获取剪贴板内容"""
        try:
            content = pyperclip.paste()
            if not content or not content.strip():
                return None
            return content
        except Exception as e:
            print(f"获取剪贴板内容失败: {str(e)}")
            return None
    
    def type_content(self, content):
        """执行键盘模拟输入"""
        if self.is_typing:
            print("正在输入中，请稍候...")
            return
        
        self.is_typing = True
        
        try:
            print(f"\n🎯 检测到快捷键触发！")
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
            
            print(f"\n✅ 输入完成！")
            print(f"共输入 {len(content)} 个字符，用时 {duration:.2f} 秒")
            print(f"平均速度: {len(content)/duration:.1f} 字符/秒")
            print("等待下次快捷键触发...\n")
            
        except pyautogui.FailSafeException:
            print("\n检测到鼠标移至屏幕角落，输入已停止（安全模式）")
        except Exception as e:
            print(f"\n输入过程中发生错误: {str(e)}")
        finally:
            self.is_typing = False
    
    def handle_hotkey(self):
        """处理热键触发"""
        content = self.get_clipboard_content()
        
        if content is None:
            print("\n⚠️ 剪贴板内容为空，无法执行输入")
            return
        
        # 在新线程中执行输入
        threading.Thread(
            target=self.type_content,
            args=(content,),
            daemon=True
        ).start()
    
    def message_loop(self):
        """Windows消息循环"""
        try:
            msg = wintypes.MSG()
            bRet = wintypes.BOOL()
            
            while True:
                # 获取消息
                bRet = self.user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                
                if bRet == 0:  # WM_QUIT
                    break
                elif bRet == -1:  # 错误
                    print("GetMessage 错误")
                    break
                else:
                    # 检查是否是热键消息
                    if msg.message == WM_HOTKEY:
                        if msg.wParam == self.hotkey_id:
                            self.handle_hotkey()
                    
                    # 分发消息
                    self.user32.TranslateMessage(ctypes.byref(msg))
                    self.user32.DispatchMessageW(ctypes.byref(msg))
                    
        except KeyboardInterrupt:
            print("\n程序被用户中断")
        except Exception as e:
            print(f"\n消息循环错误: {e}")
    
    def run(self):
        """运行程序"""
        try:
            # 注册热键
            if not self.register_hotkey():
                print("无法注册热键，程序退出")
                return
            
            print("程序正在后台运行，按 Ctrl+Shift+Q 触发输入...")
            print("按 Ctrl+C 退出程序\n")
            
            # 开始消息循环
            self.message_loop()
            
        except KeyboardInterrupt:
            print("\n程序退出")
        except Exception as e:
            print(f"\n程序运行错误: {str(e)}")
        finally:
            # 注销热键
            self.unregister_hotkey()


def check_admin_rights():
    """检查是否有管理员权限"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def main():
    """主函数"""
    print("Windows版快速键盘输入程序")
    print("=" * 40)
    
    # 检查管理员权限
    if not check_admin_rights():
        print("⚠️ 警告：程序未以管理员身份运行")
        print("如果热键无法工作，请尝试以管理员身份运行程序")
        print()
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] in ['--help', '-h', '/?']:
            print("""
使用说明：
1. 复制要输入的文本到剪贴板
2. 将光标定位到目标输入位置
3. 按下 Ctrl+Shift+Q 触发自动输入
4. 按 Ctrl+C 退出程序

注意事项：
- 如果热键无响应，请以管理员身份运行
- 输入过程中可将鼠标移至屏幕左上角紧急停止
- 确保剪贴板中有内容再触发热键
            """)
            return
    
    # 创建并运行输入器
    typer = WindowsClipboardTyper()
    typer.run()


if __name__ == "__main__":
    main()