#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TTS测试脚本
"""

from input_system.tts_engine import test_tts, speak_text

if __name__ == "__main__":
    print("=== TTS基础测试 ===")
    
    # 测试1: 基础测试
    print("1. 运行基础测试...")
    test_tts()
    
    # 测试2: 单个文本测试
    print("\n2. 测试单个文本...")
    result = speak_text("你好世界")
    print(f"朗读结果: {result}")
    
    # 测试3: 连续测试
    print("\n3. 测试连续朗读...")
    texts = ["第一", "第二", "第三"]
    for text in texts:
        result = speak_text(text)
        print(f"朗读 '{text}': {result}")
    
    print("\n=== 测试完成 ===") 