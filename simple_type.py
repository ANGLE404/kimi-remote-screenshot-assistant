#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单剪贴板键盘输入程序
功能：运行后直接将剪贴板内容通过键盘模拟输入
使用方法：python simple_type.py
"""

import pyautogui
import pyperclip
import time
import sys

def main():
    """
    主函数：获取剪贴板内容并模拟键盘输入
    """
    print("=" * 50)
    print("剪贴板键盘输入程序")
    print("=" * 50)
    
    try:
        # 获取剪贴板内容
        print("正在获取剪贴板内容...")
        content = pyperclip.paste()
        
        if not content or not content.strip():
            print("❌ 剪贴板内容为空！")
            print("请先复制一些文本到剪贴板，然后重新运行程序。")
            input("按回车键退出...")
            return
        
        print(f"✓ 获取到剪贴板内容（{len(content)} 个字符）")
        print(f"内容预览: {content[:50]}{'...' if len(content) > 50 else ''}")
        
        # 倒计时
        print("\n请将光标定位到目标输入位置...")
        for i in range(3, 0, -1):
            print(f"倒计时: {i} 秒", end='\r')
            time.sleep(1)
        print("开始输入...    ")
        
        # 配置pyautogui
        pyautogui.FAILSAFE = True  # 鼠标移至屏幕角落可停止
        pyautogui.PAUSE = 0.005
        
        start_time = time.time()
        
        # 逐字符输入
        for i, char in enumerate(content):
            if char == '\n':
                pyautogui.press('enter')
            elif char == '\t':
                pyautogui.press('tab')
            else:
                pyautogui.write(char, interval=0)
            
            # 显示进度（每100个字符）
            if (i + 1) % 100 == 0:
                progress = (i + 1) / len(content) * 100
                print(f"输入进度: {progress:.1f}% ({i + 1}/{len(content)})")
            
            # 字符间微小延迟
            time.sleep(0.005)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"\n✓ 输入完成！")
        print(f"共输入 {len(content)} 个字符")
        print(f"用时 {duration:.2f} 秒")
        print(f"平均速度: {len(content)/duration:.1f} 字符/秒")
        
    except pyautogui.FailSafeException:
        print("\n⚠️ 检测到鼠标移至屏幕角落，输入已停止（安全模式）")
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
    
    print("\n程序结束")
    input("按回车键退出...")

if __name__ == "__main__":
    main()