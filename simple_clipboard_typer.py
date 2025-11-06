#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版剪贴板键盘模拟输入程序
功能：按下Win+V快捷键，自动将剪贴板第一个内容通过键盘模拟输入到光标位置
特性：全局响应、自动获取管理员权限、简单易用

快捷键：Win + V
作者：研究生科研辅导系统
版本：1.0.0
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
MOD_WIN = 0x0008      # Windows键修饰符
WM_HOTKEY = 0x0312    # 热键消息
VK_V = 0x56           # V键虚拟键码


class SimpleClipboardTyper:
    """
    简化版剪贴板键盘输入器
    
    该类实现了基于Windows API的全局热键监听，专注于核心功能：
    通过Win+V快捷键触发剪贴板内容的键盘模拟输入。
    """
    
    def __init__(self):
        """初始化输入器"""
        self.is_typing = False
        self.hotkey_id = 1
        
        # Windows API接口
        self.user32 = ctypes.windll.user32
        self.kernel32 = ctypes.windll.kernel32
        self.shell32 = ctypes.windll.shell32
        
        # 配置pyautogui
        pyautogui.FAILSAFE = True  # 启用安全模式
        pyautogui.PAUSE = 0.005    # 操作间隔
        
        print("=" * 60)
        print("🚀 简化版剪贴板键盘输入程序")
        print("=" * 60)
        print("📋 功能：Win+V 快捷键触发剪贴板内容输入")
        print("🔐 自动获取管理员权限")
        print("⚠️ 安全提示：鼠标移至屏幕左上角可紧急停止")
        print("=" * 60)
    
    def check_admin_rights(self):
        """检查管理员权限"""
        try:
            return self.shell32.IsUserAnAdmin()
        except:
            return False
    
    def request_admin_rights(self):
        """请求管理员权限"""
        if self.check_admin_rights():
            print("✅ 程序已具有管理员权限")
            return True
        
        try:
            print("🔐 正在请求管理员权限...")
            
            # 以管理员身份重新启动程序
            result = self.shell32.ShellExecuteW(
                None,
                "runas",
                sys.executable,
                f'"{sys.argv[0]}"',
                None,
                1
            )
            
            if result > 32:
                print("✅ 管理员权限获取成功，程序重新启动中...")
                sys.exit(0)
            else:
                print("❌ 管理员权限获取失败")
                return False
                
        except Exception as e:
            print(f"❌ 权限请求错误: {e}")
            return False
    
    def register_hotkey(self):
        """注册Win+V热键"""
        try:
            result = self.user32.RegisterHotKeyW(
                None,           # 窗口句柄
                self.hotkey_id, # 热键ID
                MOD_WIN,        # Win键修饰符
                VK_V            # V键
            )
            
            if result:
                print("✅ 热键注册成功: Win + V")
                return True
            else:
                error_code = self.kernel32.GetLastError()
                print(f"❌ 热键注册失败，错误代码: {error_code}")
                if error_code == 1409:  # ERROR_HOTKEY_ALREADY_REGISTERED
                    print("   热键可能已被其他程序占用")
                return False
                
        except Exception as e:
            print(f"❌ 热键注册错误: {e}")
            return False
    
    def unregister_hotkey(self):
        """注销热键"""
        try:
            self.user32.UnregisterHotKey(None, self.hotkey_id)
            print("✅ 热键已注销")
        except Exception as e:
            print(f"⚠️ 热键注销错误: {e}")
    
    def get_clipboard_content(self):
        """获取剪贴板内容"""
        try:
            # 多次尝试获取剪贴板内容（处理并发访问）
            for attempt in range(3):
                try:
                    content = pyperclip.paste()
                    break
                except:
                    if attempt < 2:
                        time.sleep(0.1)
                        continue
                    raise
            
            if not content or not content.strip():
                return None
            
            return content
            
        except Exception as e:
            print(f"❌ 获取剪贴板内容失败: {e}")
            return None
    
    def type_content(self, content):
        """执行键盘模拟输入"""
        if self.is_typing:
            print("⚠️ 正在输入中，请稍候...")
            return
        
        self.is_typing = True
        
        try:
            print(f"\n🎯 检测到Win+V快捷键！")
            print(f"📝 准备输入内容（{len(content)} 个字符）")
            
            # 简短倒计时
            print("⏰ 请将光标定位到目标位置...")
            for i in range(2, 0, -1):
                print(f"倒计时: {i} 秒", end='\r')
                time.sleep(1)
            print("🚀 开始输入...        ")
            
            start_time = time.time()
            
            # 逐字符输入
            for i, char in enumerate(content):
                # 处理特殊字符
                if char == '\n':
                    pyautogui.press('enter')
                elif char == '\t':
                    pyautogui.press('tab')
                else:
                    pyautogui.write(char, interval=0)
                
                # 显示进度（每100个字符）
                if (i + 1) % 100 == 0:
                    progress = (i + 1) / len(content) * 100
                    print(f"📈 输入进度: {progress:.1f}% ({i + 1}/{len(content)})")
                
                # 字符间微小延迟
                time.sleep(0.01)
            
            end_time = time.time()
            duration = end_time - start_time
            speed = len(content) / duration if duration > 0 else 0
            
            print(f"\n✅ 输入完成！")
            print(f"📊 共输入 {len(content)} 个字符")
            print(f"⏱️ 用时 {duration:.2f} 秒")
            print(f"🚀 平均速度 {speed:.1f} 字符/秒")
            print("⏳ 等待下次快捷键触发...\n")
            
        except pyautogui.FailSafeException:
            print("\n🛑 检测到鼠标移至屏幕角落，输入已停止")
        except Exception as e:
            print(f"\n❌ 输入过程发生错误: {e}")
        finally:
            self.is_typing = False
    
    def handle_hotkey(self):
        """处理热键触发"""
        content = self.get_clipboard_content()
        
        if content is None:
            print("\n⚠️ 剪贴板内容为空，无法执行输入")
            return
        
        # 在新线程中执行输入，避免阻塞消息循环
        threading.Thread(
            target=self.type_content,
            args=(content,),
            daemon=True
        ).start()
    
    def message_loop(self):
        """Windows消息循环"""
        try:
            msg = wintypes.MSG()
            
            while True:
                # 获取Windows消息
                bRet = self.user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                
                if bRet == 0:  # WM_QUIT
                    break
                elif bRet == -1:  # 错误
                    print("❌ GetMessage 错误")
                    break
                else:
                    # 检查热键消息
                    if msg.message == WM_HOTKEY and msg.wParam == self.hotkey_id:
                        self.handle_hotkey()
                    
                    # 分发消息
                    self.user32.TranslateMessage(ctypes.byref(msg))
                    self.user32.DispatchMessageW(ctypes.byref(msg))
                    
        except KeyboardInterrupt:
            print("\n⏹️ 程序被用户中断")
        except Exception as e:
            print(f"\n❌ 消息循环错误: {e}")
    
    def run(self):
        """运行程序"""
        try:
            # 检查并请求管理员权限
            if not self.request_admin_rights():
                print("❌ 无法获取管理员权限，程序无法正常工作")
                input("按回车键退出...")
                return
            
            # 注册热键
            if not self.register_hotkey():
                print("❌ 无法注册热键，程序退出")
                input("按回车键退出...")
                return
            
            print("\n🎮 程序正在后台运行...")
            print("📝 按 Win+V 触发剪贴板内容输入")
            print("🔄 按 Ctrl+C 退出程序\n")
            
            # 开始消息循环
            self.message_loop()
            
        except KeyboardInterrupt:
            print("\n👋 程序正常退出")
        except Exception as e:
            print(f"❌ 程序运行错误: {e}")
        finally:
            # 清理资源
            self.unregister_hotkey()


def main():
    """主函数"""
    try:
        # 检查必要的库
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
            print("\n📦 请运行以下命令安装:")
            print(f"pip install {' '.join(missing_modules)}")
            input("按回车键退出...")
            return
        
        # 创建并运行输入器
        typer = SimpleClipboardTyper()
        typer.run()
        
    except Exception as e:
        print(f"❌ 程序启动失败: {e}")
        input("按回车键退出...")


if __name__ == "__main__":
    main()