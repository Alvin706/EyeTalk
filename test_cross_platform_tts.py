#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台TTS测试脚本
测试在不同操作系统上的TTS功能
"""

import platform
import sys
from input_system.tts_engine import speak_text

def test_cross_platform_tts():
    """测试跨平台TTS功能"""
    print("=" * 50)
    print(f"操作系统: {platform.system()}")
    print(f"Python版本: {sys.version}")
    print("=" * 50)
    
    # 测试文本
    test_texts = [
        "你好世界",
        "测试中文语音",
        "跨平台兼容性测试"
    ]
    
    print("\n开始TTS测试...")
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n{i}. 测试朗读: {text}")
        success = speak_text(text)
        print(f"   结果: {'成功' if success else '失败'}")
    
    print("\n测试完成！")
    
    # 显示平台特定信息
    if platform.system() == "Windows":
        print("\nWindows系统提示:")
        print("- 确保已安装中文语音包")
        print("- 可以在控制面板中检查语音设置")
        print("- 推荐使用微软中文语音")
    elif platform.system() == "Darwin":
        print("\nmacOS系统提示:")
        print("- 使用系统内置的中文语音")
        print("- 语音质量较好，支持完整朗读")
    elif platform.system() == "Linux":
        print("\nLinux系统提示:")
        print("- 需要安装相应的TTS引擎")
        print("- 推荐使用espeak或festival")
        print("- 树莓派系统需要额外配置")
    else:
        print(f"\n{platform.system()}系统提示:")
        print("- 使用pyttsx3引擎")
        print("- 支持多种中文语音")

if __name__ == "__main__":
    test_cross_platform_tts() 